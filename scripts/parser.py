import re
import json
import os

def parse_mln122_txt(filepath):
    """
    Parses MLN122.txt which has questions format:
    [Number/QN] Question Text
    [a/b/c/d] Option text
    [Answer letter]
    """
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return []

    with open(filepath, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines()]

    questions = []
    i = 0
    n = len(lines)
    
    while i < n:
        line = lines[i]
        if not line:
            i += 1
            continue
        
        # Check if line looks like a question header:
        # e.g., "1. Thế nào...", "QN=161 Mức độ..."
        is_num_q = re.match(r"^\d+\.\s+", line)
        is_qn_q = re.match(r"^QN=\d+", line)
        
        if is_num_q or is_qn_q:
            q_text = line
            options = {}
            # Collect options
            i += 1
            while i < n:
                opt_line = lines[i]
                if not opt_line:
                    i += 1
                    continue
                # Match options like "a) ...", "b) ...", "a. ...", "b. ..."
                opt_match = re.match(r"^([a-d])[\)\.]\s*(.*)", opt_line, re.IGNORECASE)
                if opt_match:
                    opt_letter = opt_match.group(1).lower()
                    opt_content = opt_match.group(2)
                    options[opt_letter] = opt_content
                    i += 1
                else:
                    break
            
            # Now the next line should be the answer letter: "a", "b", "c", "d"
            ans_letter = None
            while i < n and not lines[i]:
                i += 1
            
            if i < n:
                ans_line = lines[i].strip().lower()
                if ans_line in ['a', 'b', 'c', 'd']:
                    ans_letter = ans_line
                    i += 1
                else:
                    # Not a valid answer line, might be next question.
                    # We will back off
                    pass
            
            if q_text and options and ans_letter:
                # Clean question header number if present
                clean_q_text = q_text
                if is_num_q:
                    clean_q_text = re.sub(r"^\d+\.\s*", "", q_text)
                elif is_qn_q:
                    clean_q_text = re.sub(r"^QN=\d+\s*", "", q_text)
                
                questions.append({
                    "question": clean_q_text,
                    "options": options,
                    "answer": ans_letter,
                    "source": "MLN122.txt"
                })
        else:
            i += 1
            
    return questions


def parse_question_bank_extracted(filepath):
    """
    Parses Question-bank_extracted.txt:
    Each question line starts with [ans_letter] [Question header like Câu X. or X.]
    Followed by lines with option text starting with [a-d].
    """
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return []

    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    questions = []
    i = 0
    n = len(lines)
    
    while i < n:
        line = lines[i].strip()
        if not line:
            i += 1
            continue
            
        # Match lines starting with a letter, then space, then Câu X. or X.
        # e.g., "c Câu 1. Thuật ngữ..." or "d 10. Chọn phương án..."
        q_match = re.match(r"^([a-d])\s+(?:Câu\s+)?(\d+)\.\s*(.*)", line, re.IGNORECASE)
        if q_match:
            ans_letter = q_match.group(1).lower()
            q_num = q_match.group(2)
            q_content = q_match.group(3)
            
            options = {}
            i += 1
            # Read options
            while i < n:
                # Check if it is a new page separator
                if "=== PAGE" in lines[i]:
                    i += 1
                    continue
                
                opt_line = lines[i].strip()
                if not opt_line:
                    i += 1
                    continue
                
                # Check if this line is the next question
                if re.match(r"^[a-d]\s+(?:Câu\s+)?\d+\.", opt_line, re.IGNORECASE):
                    break
                
                # Match option
                opt_match = re.match(r"^([a-d])[\)\.]\s*(.*)", opt_line, re.IGNORECASE)
                if opt_match:
                    opt_letter = opt_match.group(1).lower()
                    opt_content = opt_match.group(2)
                    options[opt_letter] = opt_content
                    i += 1
                else:
                    # If it doesn't match option format, it might be a wrapped option line or invalid line
                    # For simplicity, if we don't have all options yet, we append it to the last option
                    if options:
                        last_key = list(options.keys())[-1]
                        options[last_key] += " " + opt_line
                    i += 1
            
            if q_content and len(options) >= 3 and ans_letter:
                questions.append({
                    "question": q_content,
                    "options": options,
                    "answer": ans_letter,
                    "source": f"Question-bank.pdf (Q{q_num})"
                })
        else:
            i += 1
            
    return questions

def main():
    mln122_path = r"d:\Tool\MLN122\MLN122.txt"
    pdf_extracted_path = r"C:\Users\PCPV\.gemini\antigravity-ide\brain\bfd96df8-d576-4cdd-99b7-3b9cd5dc234c\scratch\Question-bank_extracted.txt"
    
    q_mln = parse_mln122_txt(mln122_path)
    q_pdf = parse_question_bank_extracted(pdf_extracted_path)
    
    print(f"Parsed {len(q_mln)} questions from MLN122.txt")
    print(f"Parsed {len(q_pdf)} questions from Question-bank_extracted.txt")
    
    all_questions = q_mln + q_pdf
    print(f"Total parsed questions: {len(all_questions)}")
    
    # Save raw questions to a JSON file
    output_path = r"C:\Users\PCPV\.gemini\antigravity-ide\brain\bfd96df8-d576-4cdd-99b7-3b9cd5dc234c\scratch\questions_raw.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_questions, f, ensure_ascii=False, indent=2)
    print(f"Saved to {output_path}")

if __name__ == "__main__":
    main()
