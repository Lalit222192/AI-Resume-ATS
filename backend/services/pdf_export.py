import io
import logging
import os
import platform

# WeasyPrint's Python package needs Pango/GObject shared libraries. Homebrew
# installs them under /opt/homebrew/lib on Apple Silicon, but the macOS dynamic
# linker does not search that location by default for this virtual environment.
# Keep the existing fallback path and add Homebrew's path before importing
# WeasyPrint, so PDF export works without weakening any system security.
if platform.system() == 'Darwin' and os.path.isdir('/opt/homebrew/lib'):
    _homebrew_lib = '/opt/homebrew/lib'
    _fallback_paths = os.environ.get('DYLD_FALLBACK_LIBRARY_PATH', '')
    if _homebrew_lib not in _fallback_paths.split(':'):
        os.environ['DYLD_FALLBACK_LIBRARY_PATH'] = ':'.join(
            path for path in (_homebrew_lib, _fallback_paths) if path
        )

try:
    from weasyprint import HTML, CSS
    WEASYPRINT_INSTALLED = True
except ImportError:
    WEASYPRINT_INSTALLED = False

logger = logging.getLogger('ats_resume_scorer')

def generate_combined_pdf(html_docs: dict[str, str]) -> bytes:
    if not WEASYPRINT_INSTALLED:
        raise ImportError("WeasyPrint is not installed. PDF generation unavailable.")
        
    documents = []
    
    # Render all 3 HTML strings to WeasyPrint Document objects
    for name, html_str in html_docs.items():
        doc = HTML(string=html_str).render()
        documents.append(doc)
    
    # Merge them into the first document
    first_doc = documents[0]
    for other_doc in documents[1:]:
        for page in other_doc.pages:
            first_doc.pages.append(page)
            
    # Write combined PDF bytes
    pdf_bytes = first_doc.write_pdf()
    return pdf_bytes
