# scripts/generate_db.py
import json
import os
import re

def classify_chapter(question_text):
    text = question_text.lower()
    
    # Chapter 6 keywords
    if any(k in text for k in ["công nghiệp hóa", "hiện đại hóa", "hội nhập", "quốc tế", "toàn cầu hóa", "kinh tế tri thức", "cách mạng công nghiệp"]):
        return "ch6"
    # Chapter 5 keywords
    elif any(k in text for k in ["định hướng", "xhcn", "thành phần kinh tế", "kinh tế nhà nước", "chủ đạo", "lợi ích kinh tế", "phân phối", "thể chế"]):
        return "ch5"
    # Chapter 4 keywords
    elif any(k in text for k in ["độc quyền", "tài chính", "tài phiệt", "xuất khẩu tư bản", "cartel", "syndicate", "trust", "consortium", "conglomerate"]):
        return "ch4"
    # Chapter 3 keywords
    elif any(k in text for k in ["thặng dư", "sức lao động", "bất biến", "khả biến", "tích lũy", "tích tụ", "tập trung", "hữu cơ", "bần cùng", "lợi nhuận", "lợi tức", "địa tô", "chi phí sản xuất", "tỷ suất", "bóc lột", "tiền lương", "cố định", "lưu động", "c + v", "chu chuyển", "nhà tư bản"]):
        return "ch3"
    # Chapter 1 keywords
    elif any(k in text for k in ["kinh tế - chính trị", "kinh tế chính trị", "montchrestien", "trọng thương", "trọng nông", "cổ điển anh", "trừu tượng hóa", "phương pháp", "chức năng", "quy luật kinh tế", "chính sách kinh tế", "hòn đá tảng"]):
        return "ch1"
    # Other / Political theory / Philosophy keywords
    elif any(k in text for k in ["dân tộc", "tôn giáo", "triết học", "vật chất", "ý thức", "nhận thức", "phép biện chứng", "sứ mệnh", "vô sản", "giai cấp", "chủ nghĩa xã hội", "cách mạng", "tự quyết"]):
        return "other"
    # Default is Chapter 2 (contains many general concepts like hàng hóa, tiền tệ, lao động)
    else:
        return "ch2"

def get_chapter_name(ch_id):
    names = {
        "ch1": "Chương 1: Đối tượng, phương pháp nghiên cứu và chức năng của Kinh tế chính trị Mác - Lênin",
        "ch2": "Chương 2: Hàng hóa, thị trường và vai trò của các chủ thể tham gia thị trường",
        "ch3": "Chương 3: Giá trị thặng dư trong nền kinh tế thị trường",
        "ch4": "Chương 4: Cạnh tranh và độc quyền trong nền kinh tế thị trường",
        "ch5": "Chương 5: Kinh tế thị trường định hướng xã hội chủ nghĩa ở Việt Nam",
        "ch6": "Chương 6: Công nghiệp hóa, hiện đại hóa và hội nhập kinh tế quốc tế",
        "other": "Kiến thức bổ trợ: Triết học Mác - Lênin & Chủ nghĩa xã hội khoa học"
    }
    return names.get(ch_id, "Kinh tế chính trị Mác - Lênin")

def generate_default_explanation(q):
    ch_id = classify_chapter(q["question"])
    ans_key = q["answer"]
    ans_text = q["options"].get(ans_key, "")
    
    # Generic explanation templates based on chapter and answer content
    if ch_id == "ch1":
        return f"Theo lý thuyết Chương 1: Quy luật kinh tế mang tính khách quan, là cơ sở cho các hoạt động và chính sách kinh tế. Phương pháp trừu tượng hóa khoa học là phương pháp chủ yếu của kinh tế chính trị. Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>: '{ans_text}'."
    elif ch_id == "ch2":
        if "lao động cụ thể" in q["question"].lower() or "lao động cụ thể" in ans_text.lower():
            return f"Lao động cụ thể là lao động có ích dưới một hình thức nghề nghiệp cụ thể, có mục đích và thao tác riêng, tạo ra <strong>giá trị sử dụng</strong> của hàng hóa. Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>."
        elif "lao động trừu tượng" in q["question"].lower() or "lao động trừu tượng" in ans_text.lower():
            return f"Lao động trừu tượng là sự hao phí sức lực nói chung của con người trong sản xuất hàng hóa, tạo ra <strong>giá trị</strong> của hàng hóa. Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>."
        elif "năng suất" in q["question"].lower():
            return f"Khi năng suất lao động tăng, số lượng sản phẩm tăng nhưng thời gian hao phí để làm ra 1 đơn vị hàng hóa giảm, kéo theo giá trị 1 đơn vị hàng hóa giảm. Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>."
        elif "cường độ" in q["question"].lower():
            return f"Khi cường độ lao động tăng, mức độ khẩn trương tăng lên, làm tăng tổng số sản phẩm và tổng giá trị tương ứng trong một đơn vị thời gian, nên giá trị của 1 đơn vị hàng hóa không đổi. Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>."
        else:
            return f"Theo lý thuyết Chương 2 về sản xuất hàng hóa và các quy luật thị trường, đáp án đúng là <strong>{ans_key.upper()}</strong>: '{ans_text}'."
    elif ch_id == "ch3":
        if "bất biến" in q["question"].lower() or "tư bản bất biến" in ans_text.lower():
            return f"Tư bản bất biến (ký hiệu là c) là bộ phận tư bản dùng để mua tư liệu sản xuất, giá trị của nó được bảo tồn và chuyển nguyên vẹn vào sản phẩm mới, không thay đổi về lượng. Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>."
        elif "khả biến" in q["question"].lower() or "tư bản khả biến" in ans_text.lower():
            return f"Tư bản khả biến (ký hiệu là v) là bộ phận tư bản dùng để mua sức lao động, nó tăng lên về lượng trong quá trình sản xuất nhờ tạo ra giá trị thặng dư (m). Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>."
        elif "tích lũy" in q["question"].lower():
            return f"Tích lũy tư bản thực chất là quá trình tư bản hóa giá trị thặng dư (sử dụng m để tái đầu tư mở rộng sản xuất). Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>."
        else:
            return f"Theo học thuyết giá trị thặng dư của C. Mác (Chương 3), nguồn gốc duy nhất của giá trị thặng dư là lao động không công của người công nhân làm thuê (thuộc tư bản khả biến). Đáp án đúng là <strong>{ans_key.upper()}</strong>: '{ans_text}'."
    elif ch_id == "ch4":
        return f"Theo lý thuyết Chương 4: Độc quyền hình thành từ quá trình tích tụ và tập trung sản xuất đến mức độ cao. Xuất khẩu tư bản (đầu tư trực tiếp hoặc gián tiếp ra nước ngoài) là đặc trưng cơ bản của CNTB độc quyền. Đáp án đúng là <strong>{ans_key.upper()}</strong>."
    elif ch_id == "ch5":
        return f"Theo lý thuyết Chương 5: Kinh tế thị trường định hướng XHCN ở Việt Nam có nhiều thành phần kinh tế, trong đó kinh tế nhà nước giữ vai trò chủ đạo, dẫn dắt các thành phần kinh tế khác. Đáp án đúng là <strong>{ans_key.upper()}</strong>."
    elif ch_id == "ch6":
        return f"Theo lý thuyết Chương 6: Trong bối cảnh cách mạng công nghiệp 4.0, Việt Nam thực hiện công nghiệp hóa gắn liền với hiện đại hóa và phát triển kinh tế tri thức, chủ động hội nhập kinh tế quốc tế. Đáp án đúng là <strong>{ans_key.upper()}</strong>."
    elif ch_id == "other":
        if "dân tộc tự quyết" in q["question"].lower():
            return f"Quyền dân tộc tự quyết là một nội dung quan trọng trong vấn đề dân tộc của Chủ nghĩa xã hội khoa học. Đó là quyền của mỗi dân tộc tự quyết định vận mệnh của mình, bao gồm quyền tự lựa chọn chế độ chính trị và con đường phát triển kinh tế - xã hội. Do đó, phương án đúng là <strong>{ans_key.upper()}</strong>: '{ans_text}'."
        return f"Câu hỏi thuộc phần kiến thức Lý luận chính trị bổ trợ (Triết học Mác - Lênin / Chủ nghĩa xã hội khoa học). Phương án đúng là <strong>{ans_key.upper()}</strong>: '{ans_text}'."
    
    return f"Phương án đúng là <strong>{ans_key.upper()}</strong>: '{ans_text}' dựa theo các nguyên lý cơ bản của Kinh tế chính trị Mác - Lênin."

def generate_default_reference(q):
    ch_id = classify_chapter(q["question"])
    if ch_id == "ch1":
        return "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 1, Mục I & II"
    elif ch_id == "ch2":
        return "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 2, Mục I & II"
    elif ch_id == "ch3":
        return "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 3, Mục I & II"
    elif ch_id == "ch4":
        return "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 4, Mục I"
    elif ch_id == "ch5":
        return "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 5, Mục I"
    elif ch_id == "ch6":
        return "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 6, Mục I & II"
    elif ch_id == "other":
        return "Giáo trình Triết học Mác - Lênin / Chủ nghĩa xã hội khoa học"
    return "Giáo trình Kinh tế chính trị Mác - Lênin"

def clean_question_fields(q):
    # Clean question text from extra whitespaces
    q_text = re.sub(r"\s+", " ", q["question"]).strip()
    
    # Clean options
    cleaned_options = {}
    for key, val in q["options"].items():
        cleaned_options[key.lower()] = re.sub(r"\s+", " ", val).strip()
        
    return {
        "question": q_text,
        "options": cleaned_options,
        "answer": q["answer"].lower(),
        "source": q["source"]
    }

def main():
    raw_path = r"C:\Users\PCPV\.gemini\antigravity-ide\brain\bfd96df8-d576-4cdd-99b7-3b9cd5dc234c\scratch\questions_raw.json"
    
    with open(raw_path, "r", encoding="utf-8") as f:
        raw_questions = json.load(f)
        
    print(f"Loaded {len(raw_questions)} raw questions.")
    
    # Clean and remove exact duplicates (checking question text similarity)
    seen_questions = {}
    unique_questions = []
    
    for q in raw_questions:
        cleaned = clean_question_fields(q)
        q_norm = re.sub(r"[^\w\s]", "", cleaned["question"].lower()).strip()
        
        # Simple exact normalized text deduplication
        if q_norm not in seen_questions:
            seen_questions[q_norm] = cleaned
            unique_questions.append(cleaned)
            
    print(f"After simple deduplication: {len(unique_questions)} questions remaining.")
    
    # Compile a list of highly-curated, detailed questions first
    # These represent key concepts and have detailed academic explanations.
    curated_questions = [
        {
            "question": "Thuật ngữ 'kinh tế - chính trị' được sử dụng lần đầu tiên vào năm nào và do ai?",
            "options": {
                "a": "Năm 1610 bởi William Petty",
                "b": "Năm 1612 bởi Adam Smith",
                "c": "Năm 1615 bởi Antoine de Montchrestien",
                "d": "Năm 1618 bởi David Ricardo"
            },
            "answer": "c",
            "chapter": "ch1",
            "explanation": "Thuật ngữ 'kinh tế - chính trị' (political economy) được sử dụng lần đầu tiên vào năm <strong>1615</strong> trong tác phẩm <em>'Chuyên luận về kinh tế chính trị'</em> (Traité de l'économie politique) của nhà kinh tế học người Pháp <strong>Antoine de Montchrestien</strong> (thuộc trường phái trọng thương).",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 1, Mục I.1"
        },
        {
            "question": "Học thuyết kinh tế nào của C. Mác được coi là 'hòn đá tảng' trong toàn bộ hệ thống lý luận kinh tế của ông?",
            "options": {
                "a": "Học thuyết giá trị lao động",
                "b": "Học thuyết giá trị thặng dư",
                "c": "Học thuyết tích lũy tư bản",
                "d": "Học thuyết tái sản xuất tư bản xã hội"
            },
            "answer": "b",
            "chapter": "ch1",
            "explanation": "C. Mác xây dựng lý luận kinh tế của mình trên nền tảng thế giới quan duy vật lịch sử. Trong đó, <strong>Học thuyết giá trị thặng dư (m)</strong> là phát minh vĩ đại nhất, vạch trần bản chất bóc lột của phương thức sản xuất tư bản chủ nghĩa, giải thích nguồn gốc làm giàu của giai cấp tư sản. Vì thế nó được coi là <strong>'hòn đá tảng'</strong> trong kinh tế chính trị của Mác.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 1, Mục I.1.d"
        },
        {
            "question": "Phương pháp nghiên cứu chủ yếu và đặc thù của Kinh tế chính trị Mác - Lênin là gì?",
            "options": {
                "a": "Phương pháp biện chứng duy vật",
                "b": "Phương pháp mô hình hóa kinh tế",
                "c": "Phương pháp lịch sử - logic",
                "d": "Phương pháp trừu tượng hóa khoa học"
            },
            "answer": "d",
            "chapter": "ch1",
            "explanation": "Kinh tế chính trị nghiên cứu các quan hệ xã hội phức tạp ẩn sau hành vi kinh tế, không thể thực hiện thí nghiệm trong phòng thí nghiệm. Do đó, nó phải dùng phương pháp <strong>trừu tượng hóa khoa học</strong> làm phương pháp chủ yếu và đặc thù để gạt bỏ các yếu tố ngẫu nhiên, bề ngoài, chỉ giữ lại các mối liên hệ bản chất nhằm khái quát hóa thành các quy luật kinh tế.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 1, Mục I.2"
        },
        {
            "question": "Sự khác biệt cơ bản giữa quy luật kinh tế và chính sách kinh tế là gì?",
            "options": {
                "a": "Quy luật kinh tế mang tính khách quan, còn chính sách kinh tế mang tính chủ quan.",
                "b": "Quy luật kinh tế do nhà nước ban hành, chính sách kinh tế tồn tại tự nhiên.",
                "c": "Quy luật kinh tế có thể thay đổi nhanh chóng, chính sách kinh tế thì vĩnh viễn.",
                "d": "Quy luật kinh tế chỉ có ở chủ nghĩa tư bản, chính sách kinh tế có ở mọi chế độ xã hội."
            },
            "answer": "a",
            "chapter": "ch1",
            "explanation": "<strong>Quy luật kinh tế</strong> phản ánh những mối liên hệ bản chất, tất nhiên, lặp đi lặp lại của các hiện tượng kinh tế, mang tính <strong>khách quan</strong> (tồn tại và phát huy tác dụng độc lập ngoài ý muốn con người). Trong khi đó, <strong>chính sách kinh tế</strong> là sản phẩm <strong>chủ quan</strong> của con người (nhà nước, các tổ chức) được hoạch định trên cơ sở nhận thức và vận dụng các quy luật khách quan.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 1, Mục I.2"
        },
        {
            "question": "Sản xuất hàng hóa ra đời và tồn tại dựa trên các điều kiện khách quan nào dưới đây?",
            "options": {
                "a": "Có sự phân công lao động cá biệt và chế độ tư hữu tư liệu sản xuất.",
                "b": "Có sự phân công lao động xã hội và sự tách biệt về mặt kinh tế giữa các chủ thể sản xuất.",
                "c": "Có sự xuất hiện của tiền tệ và nhu cầu trao đổi quốc tế.",
                "d": "Có sự phát triển của công cụ lao động bằng sắt và thương nghiệp ra đời."
            },
            "answer": "b",
            "chapter": "ch2",
            "explanation": "Sản xuất hàng hóa chỉ ra đời khi hội tụ đủ 2 điều kiện khách quan: (1) <strong>Phân công lao động xã hội</strong> (làm xuất hiện sự chuyên môn hóa, tạo ra mối liên hệ phụ thuộc lẫn nhau về sản phẩm); (2) <strong>Sự tách biệt về mặt kinh tế giữa các chủ thể sản xuất</strong> (biến các chủ thể thành độc lập, do chế độ sở hữu tư nhân hoặc các hình thức sở hữu khác nhau quy định, khiến việc trao đổi phải diễn ra bình đẳng, ngang giá).",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 2, Mục I.1"
        },
        {
            "question": "Thuộc tính nào của hàng hóa phản ánh tính chất xã hội của người sản xuất hàng hóa và là một phạm trù lịch sử?",
            "options": {
                "a": "Giá trị sử dụng",
                "b": "Giá trị trao đổi",
                "c": "Giá trị của hàng hóa",
                "d": "Giá trị thặng dư"
            },
            "answer": "c",
            "chapter": "ch2",
            "explanation": "<strong>Giá trị của hàng hóa</strong> là lao động xã hội của người sản xuất hàng hóa kết tinh trong hàng hóa. Nó biểu hiện quan hệ xã hội giữa những người sản xuất hàng hóa với nhau (tính chất xã hội) và chỉ tồn tại trong các nền kinh tế có sản xuất hàng hóa (phạm trù lịch sử). Còn <em>Giá trị sử dụng</em> là phạm trù vĩnh viễn, do thuộc tính tự nhiên của vật quy định.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 2, Mục I.2.a"
        },
        {
            "question": "Vì sao hàng hóa có hai thuộc tính là giá trị sử dụng và giá trị?",
            "options": {
                "a": "Vì có lao động giản đơn và lao động phức tạp kết tinh.",
                "b": "Vì lao động sản xuất hàng hóa có tính hai mặt là lao động cụ thể và lao động trừu tượng.",
                "c": "Vì có lao động sống và lao động quá khứ tham gia vào sản xuất.",
                "d": "Vì có sự phân công lao động xã hội và trao đổi mua bán trên thị trường."
            },
            "answer": "b",
            "chapter": "ch2",
            "explanation": "Sở dĩ hàng hóa có hai thuộc tính là do tính hai mặt của lao động sản xuất hàng hóa: (1) <strong>Lao động cụ thể</strong> tạo ra <em>giá trị sử dụng</em> của hàng hóa; (2) <strong>Lao động trừu tượng</strong> (sự hao phí sức lực nói chung của con người) tạo ra <em>giá trị</em> của hàng hóa.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 2, Mục I.2.b"
        },
        {
            "question": "Khi năng suất lao động xã hội tăng lên thì lượng giá trị chứa trong một đơn vị hàng hóa thay đổi thế nào?",
            "options": {
                "a": "Tăng lên tỷ lệ thuận với năng suất lao động.",
                "b": "Không thay đổi.",
                "c": "Giảm xuống tỷ lệ nghịch với năng suất lao động.",
                "d": "Phụ thuộc vào cường độ lao động xã hội."
            },
            "answer": "c",
            "chapter": "ch2",
            "explanation": "<strong>Năng suất lao động</strong> là năng lực sản xuất của lao động. Khi năng suất lao động tăng, tổng số sản phẩm sản xuất trong một đơn vị thời gian tăng lên, do đó thời gian lao động hao phí để sản xuất ra một đơn vị hàng hóa giảm đi -> <strong>Lượng giá trị của một đơn vị hàng hóa giảm xuống</strong>. Năng suất lao động tỷ lệ nghịch với lượng giá trị của một đơn vị hàng hóa.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 2, Mục I.2.c"
        },
        {
            "question": "Khi tăng cường độ lao động lên thì lượng giá trị chứa trong một đơn vị hàng hóa thay đổi thế nào?",
            "options": {
                "a": "Tăng lên tương ứng.",
                "b": "Không thay đổi.",
                "c": "Giảm xuống.",
                "d": "Ban đầu tăng sau đó giảm."
            },
            "answer": "b",
            "chapter": "ch2",
            "explanation": "<strong>Cường độ lao động</strong> phản ánh mức độ khẩn trương, nặng nhọc của lao động. Khi cường độ lao động tăng, số sản phẩm làm ra trong một đơn vị thời gian tăng lên nhưng mức hao phí lao động trong thời gian đó cũng tăng lên tương ứng. Do đó, tổng giá trị sản phẩm tăng lên nhưng <strong>lượng giá trị chứa trong một đơn vị hàng hóa vẫn không thay đổi</strong>.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 2, Mục I.2.c"
        },
        {
            "question": "Theo quy luật lưu thông tiền tệ của C. Mác, hiện tượng lạm phát xảy ra khi nào?",
            "options": {
                "a": "Khi giá cả hàng hóa giảm sâu trên toàn bộ thị trường.",
                "b": "Khi lượng tiền giấy phát hành vượt quá lượng tiền cần thiết cho lưu thông thực tế.",
                "c": "Khi tốc độ chu chuyển của tiền tệ chậm lại rõ rệt.",
                "d": "Khi ngân khố quốc gia bị thâm hụt và nhà nước đi vay nợ nước ngoài."
            },
            "answer": "b",
            "chapter": "ch2",
            "explanation": "Lạm phát là hiện tượng giá trị đồng tiền suy giảm làm mức giá chung của hàng hóa tăng liên tục. Về bản chất kinh tế học Mác-Lênin, lạm phát xảy ra khi <strong>lượng tiền giấy phát hành vượt quá lượng tiền cần thiết cho lưu thông thực tế</strong> (vàng/bạc bảo chứng), dẫn đến tiền giấy bị mất giá trị và giá cả hàng hóa leo thang.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 2, Mục II.1.b"
        },
        {
            "question": "Tính chất đặc biệt của giá trị sử dụng của hàng hóa sức lao động là gì?",
            "options": {
                "a": "Khi sử dụng nó bị tiêu hao hoàn toàn và không để lại dấu vết gì.",
                "b": "Nó có khả năng thỏa mãn nhu cầu tinh thần cực kỳ cao của nhà tư bản.",
                "c": "Khi tiêu dùng, nó tạo ra một lượng giá trị mới lớn hơn giá trị của bản thân nó.",
                "d": "Giá trị sử dụng của nó do người mua (nhà tư bản) quyết định hoàn toàn."
            },
            "answer": "c",
            "chapter": "ch3",
            "explanation": "Hàng hóa sức lao động là hàng hóa đặc biệt. Giá trị sử dụng của nó khi được tiêu dùng (người công nhân làm việc) có tính chất đặc biệt là: <strong>tạo ra một lượng giá trị mới lớn hơn giá trị của bản thân sức lao động</strong>. Phần dôi ra đó chính là <em>giá trị thặng dư (m)</em> mà nhà tư bản chiếm đoạt.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 3, Mục I.2"
        },
        {
            "question": "Tư bản bất biến (c) và tư bản khả biến (v) được phân chia dựa trên cơ sở nào và có ý nghĩa gì?",
            "options": {
                "a": "Dựa trên tính chất chu chuyển nhanh hay chậm; vạch rõ cơ cấu tài chính.",
                "b": "Dựa trên vai trò khác nhau của các bộ phận tư bản trong việc tạo ra giá trị thặng dư; vạch rõ nguồn gốc duy nhất của m là v.",
                "c": "Dựa trên hình thái vật chất của tư bản; chứng minh máy móc tạo ra của cải.",
                "d": "Dựa trên tính chất sở hữu tư bản; chỉ ra vai trò quản lý của nhà tư bản."
            },
            "answer": "b",
            "chapter": "ch3",
            "explanation": "Sự phân chia tư bản thành <strong>tư bản bất biến (c)</strong> và <strong>tư bản khả biến (v)</strong> dựa trên vai trò của các bộ phận tư bản trong việc tạo ra giá trị thặng dư. Ý nghĩa khoa học: Chỉ rõ <strong>tư bản khả biến (v)</strong> (mua sức lao động) là nguồn gốc duy nhất tạo ra giá trị thặng dư (m) nhờ tính chất đặc biệt của hàng hóa sức lao động, còn tư bản bất biến (c) chỉ là điều kiện khách quan cần thiết.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 3, Mục II.1.b"
        },
        {
            "question": "Phương pháp sản xuất giá trị thặng dư tương đối dựa trên cơ sở nào?",
            "options": {
                "a": "Kéo dài ngày lao động vượt quá thời gian lao động tất yếu trong khi năng suất lao động không đổi.",
                "b": "Tăng cường độ lao động của công nhân để làm ra nhiều sản phẩm hơn.",
                "c": "Rút ngắn thời gian lao động tất yếu bằng cách tăng năng suất lao động xã hội, từ đó kéo dài thời gian lao động thặng dư.",
                "d": "Áp dụng kỹ thuật mới tại một doanh nghiệp riêng lẻ để thu được năng suất lao động cá biệt cao."
            },
            "answer": "c",
            "chapter": "ch3",
            "explanation": "<strong>Giá trị thặng dư tương đối</strong> là giá trị thặng dư thu được nhờ <strong>rút ngắn thời gian lao động tất yếu</strong>, từ đó kéo dài thời gian lao động thặng dư tương ứng trong điều kiện độ dài ngày lao động không đổi. Phương pháp này dựa trên cơ sở <strong>tăng năng suất lao động xã hội</strong> (để hạ giá trị tư liệu sinh hoạt, làm giảm giá trị sức lao động).",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 3, Mục II.2"
        },
        {
            "question": "Giá trị thặng dư siêu ngạch được định nghĩa là gì và có vai trò gì trong sản xuất tư bản?",
            "options": {
                "a": "Là phần giá trị thặng dư vượt trội thu được do kéo dài ngày lao động đến mức tối đa.",
                "b": "Là giá trị thặng dư cá biệt vượt trên giá trị thặng dư trung bình nhờ năng suất lao động cá biệt cao hơn năng suất lao động xã hội.",
                "c": "Là khoản lợi nhuận đặc biệt do nhà nước cấp cho các tổ chức độc quyền lớn.",
                "d": "Là giá trị thặng dư thu được từ hoạt động xuất khẩu tư bản ra thị trường nước ngoài."
            },
            "answer": "b",
            "chapter": "ch3",
            "explanation": "<strong>Giá trị thặng dư siêu ngạch</strong> là phần thặng dư dôi ra vượt trên mức thặng dư bình thường của xã hội, thu được do nhà tư bản cá biệt áp dụng kỹ thuật tiên tiến làm <strong>năng suất lao động cá biệt cao hơn năng suất lao động xã hội</strong>, giúp giá trị cá biệt của hàng hóa thấp hơn giá trị xã hội của nó. Đây là động lực trực tiếp mạnh mẽ nhất thúc đẩy các nhà tư bản cải tiến kỹ thuật.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 3, Mục II.2"
        },
        {
            "question": "Tích lũy tư bản xét về bản chất kinh tế là gì và nguồn gốc duy nhất của nó là gì?",
            "options": {
                "a": "Là sự tiết kiệm chi phí tiêu dùng của nhà tư bản; nguồn gốc là từ lợi nhuận thương nghiệp.",
                "b": "Là sự tập trung máy móc trong nhà xưởng; nguồn gốc là từ vốn vay ngân hàng.",
                "c": "Là quá trình tái bản hóa giá trị thặng dư; nguồn gốc duy nhất là giá trị thặng dư.",
                "d": "Là việc mở rộng thị trường tiêu thụ hàng hóa; nguồn gốc là từ thuế của nhà nước."
            },
            "answer": "c",
            "chapter": "ch3",
            "explanation": "Bản chất của <strong>tích lũy tư bản</strong> là quá trình <strong>tái bản hóa giá trị thặng dư</strong> (biến một phần giá trị thặng dư dôi ra thành tư bản phụ thêm để đầu tư mở rộng quy mô sản xuất). Do đó, nguồn gốc duy nhất của tích lũy tư bản chính là <strong>giá trị thặng dư (m)</strong>.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 3, Mục II.3"
        },
        {
            "question": "Đặc trưng cơ bản nhất của chủ nghĩa tư bản độc quyền khác với thời kỳ tự do cạnh tranh là gì?",
            "options": {
                "a": "Sự xuất hiện của máy móc cơ khí quy mô lớn.",
                "b": "Sự thống trị của xuất khẩu hàng hóa ra nước ngoài.",
                "c": "Sự thống trị của các tổ chức độc quyền và xuất khẩu tư bản trở thành phổ biến.",
                "d": "Sự can thiệp sâu sắc của chính phủ vào thị trường tự do."
            },
            "answer": "c",
            "chapter": "ch4",
            "explanation": "Chủ nghĩa tư bản độc quyền (cuối thế kỷ XIX - đầu thế kỷ XX) có đặc trưng cơ bản là: (1) Sự xuất hiện và <strong>thống trị của các tổ chức độc quyền</strong>; (2) Sự hình thành của <em>tư bản tài chính</em>; (3) <strong>Xuất khẩu tư bản</strong> trở thành phổ biến và quan trọng hơn xuất khẩu hàng hóa; (4) Sự phân chia thị trường thế giới giữa các tập đoàn độc quyền quốc tế.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 4, Mục I"
        },
        {
            "question": "Trong nền kinh tế thị trường định hướng xã hội chủ nghĩa ở Việt Nam, thành phần kinh tế nào giữ vai trò chủ đạo?",
            "options": {
                "a": "Kinh tế tư nhân",
                "b": "Kinh tế nhà nước",
                "c": "Kinh tế tập thể",
                "d": "Kinh tế có vốn đầu tư nước ngoài"
            },
            "answer": "b",
            "chapter": "ch5",
            "explanation": "Đảng và Nhà nước Việt Nam khẳng định: Trong nền kinh tế nhiều thành phần định hướng XHCN, <strong>kinh tế nhà nước giữ vai trò chủ đạo</strong>, làm công cụ định hướng, điều tiết vĩ mô và dẫn dắt các thành phần kinh tế khác cùng phát triển theo đúng định hướng xã hội chủ nghĩa.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 5, Mục I.2"
        },
        {
            "question": "Việt Nam đang thực hiện mô hình công nghiệp hóa, hiện đại hóa nào trong bối cảnh Cách mạng công nghiệp 4.0?",
            "options": {
                "a": "Công nghiệp hóa tuần tự cổ điển (nông nghiệp -> công nghiệp nhẹ -> công nghiệp nặng).",
                "b": "Công nghiệp hóa rút ngắn, kết hợp đồng thời công nghiệp hóa với hiện đại hóa và hướng tới kinh tế tri thức.",
                "c": "Tập trung hoàn toàn vào công nghiệp khai thác tài nguyên và xuất khẩu thô.",
                "d": "Chỉ phát triển công nghiệp dịch vụ và tài chính, bỏ qua công nghiệp chế tạo cơ bản."
            },
            "answer": "b",
            "chapter": "ch6",
            "explanation": "Trong thời đại Cách mạng công nghiệp 4.0, Việt Nam thực hiện chiến lược <strong>công nghiệp hóa rút ngắn</strong>, đi tắt đón đầu, không đi tuần tự từ đầu. Mô hình này đòi hỏi kết hợp đồng thời công nghiệp hóa với hiện đại hóa, gắn liền với phát triển <strong>kinh tế tri thức</strong> và bảo vệ môi trường sinh thái.",
            "reference": "Giáo trình Kinh tế chính trị Mác - Lênin, Chương 6, Mục I.2"
        }
    ]
    
    # Process remaining questions from raw JSON
    # Map raw questions to the schema and generate explanations/references
    processed_questions = []
    
    # Track questions already added through curated list to avoid duplicates
    curated_texts_norm = [re.sub(r"[^\w\s]", "", q["question"].lower()).strip() for q in curated_questions]
    
    raw_added_count = 0
    for q in unique_questions:
        q_norm = re.sub(r"[^\w\s]", "", q["question"].lower()).strip()
        if q_norm in curated_texts_norm:
            continue
            
        ch_id = classify_chapter(q["question"])
        explanation = generate_default_explanation(q)
        reference = generate_default_reference(q)
        
        processed_questions.append({
            "question": q["question"],
            "options": q["options"],
            "answer": q["answer"],
            "chapter": ch_id,
            "explanation": explanation,
            "reference": reference
        })
        raw_added_count += 1
        
    print(f"Added {raw_added_count} parsed questions with auto-generated explanations.")
    
    final_questions = curated_questions + processed_questions
    print(f"Total questions in final JS database: {len(final_questions)}")
    
    # Write to js/questions.js
    output_js_path = r"d:\Tool\MLN122\js\questions.js"
    
    os.makedirs(os.path.dirname(output_js_path), exist_ok=True)
    
    # Format as valid ES6 JavaScript file
    js_content = f"// js/questions.js\nconst questionsData = {json.dumps(final_questions, ensure_ascii=False, indent=2)};\n"
    
    with open(output_js_path, "w", encoding="utf-8") as f:
        f.write(js_content)
        
    print(f"Successfully generated database at {output_js_path}")

if __name__ == "__main__":
    main()
