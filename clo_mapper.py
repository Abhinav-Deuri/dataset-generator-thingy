import spacy
from spacy_layout import spaCyLayout
import pandas as pd
from transformers import pipeline

# This function now accepts the layout object
def extract_matching_content_from_doc(doc):
    """Extracts content related to activities and assessments from a document."""
    matches = [
        "weekly lectures", "lectures", "schedules", "topic", "learning objectives", "readings", "activities", "week",
        "assignments", "questions", "attempt the following", "solve the following", "solve following", "attempt following"
    ]
    
    matching_content = []
    for span in doc.spans.get("layout", []):
        heading = str(span._.heading or "").lower()
        content_text = ""
        
        if span.label_.lower() == 'table' and span._.data is not None:
            content_df = span._.data
            content_text = ' '.join(str(col) for col in content_df.columns).lower()
            content_text += content_df.to_string().lower()
        else:
            content_text = str(span.text or "").lower()

        if any(match in text for text in [heading, content_text] for match in matches):
            # For tables, we combine data into a processable string
            if isinstance(span._.data, pd.DataFrame):
                combined_rows = []
                for _, row in span._.data.iterrows():
                    # Join non-empty cell values into a single string for the row
                    row_text = ' | '.join(str(item) for item in row.values if pd.notna(item) and str(item).strip())
                    if row_text:
                        combined_rows.append(row_text)
                matching_content.extend(combined_rows)
            elif span.text:
                 matching_content.append(span.text)

    return list(filter(None, matching_content)) # Return non-empty items

# This function now accepts the pre-loaded classifier
def map_items_against_clos(clos, items_to_map, classifier, threshold=0.5):
    """Maps a list of items (activities/questions) against a list of CLOs."""
    mapping = []
    for item in items_to_map:
        if not isinstance(item, str) or not item.strip():
            continue
        
        try:
            result = classifier(item, clos, multi_label=True)
            
            # Filter labels by threshold
            labels_and_scores = sorted(zip(result['labels'], result['scores']), key=lambda x: x[1], reverse=True)
            
            filtered_labels = [label for label, score in labels_and_scores if score > threshold]
            filtered_scores = [score for _, score in labels_and_scores if score > threshold]

            # If no score is above threshold, take the top one
            if not filtered_labels:
                filtered_labels = [labels_and_scores[0][0]]
                filtered_scores = [labels_and_scores[0][1]]

            mapping.append({
                'item': item,
                'mapped_clos': filtered_labels,
                'scores': filtered_scores,
            })
        except Exception as e:
            print(f"Could not map item: '{item}'. Error: {e}")
            continue
            
    return mapping

# Main function now accepts pre-loaded models
def clo_mapper(pdf_path, clos, nlp, classifier, threshold=0.5):
    """
    Main function to map activities in a PDF to a list of CLOs.
    Accepts pre-loaded models for performance.
    """
    layout = spaCyLayout(nlp)
    doc = layout(pdf_path)
    
    extracted_content = extract_matching_content_from_doc(doc)
    
    if not extracted_content:
        return []
        
    mapped_content = map_items_against_clos(clos=clos, items_to_map=extracted_content, classifier=classifier, threshold=threshold)
    
    return mapped_content
