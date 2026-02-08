import spacy
from transformers import pipeline
from spacy_layout import spaCyLayout

# This function is now separate and accepts the layout object
def extract_clos_from_doc(doc):
    """Extracts CLO-like text from a spaCy Layout processed document."""
    clos = []
    clo_patterns = [
        "upon completion of the course", "upon completion", "learning outcomes", 
        "course outcomes", "learning objectives", "course objectives",
        "students will be able to", "upon successful completion"
    ]
    
    for span in doc.spans.get("layout", []):
        span_heading = str(span._.heading or "").lower()
        span_text = str(span.text or "")
        
        if any(pattern in heading for heading in [span_heading, span_text.lower()] for pattern in clo_patterns):
            if span_text and span_text not in clos:  # Avoid duplicates and empty strings
                clos.append(span_text)
    
    return clos

# This function now accepts the pre-loaded classifier
def identify_blooms_levels(clo, classifier):
    """Identifies Bloom's level for a given CLO text using a zero-shot classifier."""
    blooms_levels = [
        "remembering - recall facts and basic concepts",
        "understanding - explain ideas or concepts", 
        "applying - use information in new situations",
        "analyzing - draw connections among ideas",
        "evaluating - justify a stand or decision",
        "creating - produce new or original work"
    ]
    result = classifier(clo, blooms_levels)
    return {"blooms_level": result['labels'][0], "confidence_score": result['scores'][0]}

# Main function now accepts pre-loaded models
def clo_extractor(pdf_path, nlp, classifier):
    """
    Main function to extract and structure CLOs from a PDF.
    Accepts pre-loaded spaCy and Hugging Face models for performance.
    """
    layout = spaCyLayout(nlp)
    doc = layout(pdf_path)
    clos = extract_clos_from_doc(doc)
    
    structured_clos = []
    for clo in clos:
        try:
            identified_blooms = identify_blooms_levels(clo=clo, classifier=classifier)
            structured_clos.append({
                "clo": clo,
                "blooms_levels": identified_blooms['blooms_level'],
                "confidence_score": identified_blooms['confidence_score']
            })
        except Exception as e:
            print(f"Could not classify CLO: '{clo}'. Error: {e}")
            continue
        
    return structured_clos
