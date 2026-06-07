import re


_HOOKS = [
    "Sốc chưa,",
    "Ê mày ơi,",
    "Pha này đỉnh nóc kì dịch luôn,",
    "Nói thiệt nha,",
    "Có bao giờ mày nghĩ,",
    "Đảm bảo mày chưa thấy cái này bao giờ,",
    "Ê ê, khoan đã,",
    "Nghe nè nghe nè,",
    "Nói cho mày biết,",
    "Thề luôn,",
    "Không hiểu sao,",
    "Kiểu như,",
    "Mày ơi là mày,",
    "Sao cũng được nhưng mà,",
    "Ê mày, để tao kể,",
    "Lạ lùng chưa,",
    "Cực kì luôn,",
    "Okay nghe nè,",
]

_FILLERS = [
    "kiểu dễ thương không chịu nổi luôn ấy",
    "xem là mê liền nha tụi bà",
    "cực phẩm luôn mấy bồ ơi",
    "không xem là phí cả thanh xuân đó",
    "tui khuyên mày nên lưu lại gấp",
    "về sau có cần thì mở ra xem tiếp nha",
    "dùng thử phát là mê liền luôn ấy",
    "nghiện từ cái nhìn đầu tiên luôn",
    "cực kì đáng để thử nha mấy bồ",
    "màu sắc nhìn phê pha luôn ấy",
    "mở mang tầm mắt luôn đó trời",
    "tâm huyết lắm luôn nha mấy bà",
    "có cái này hay ho quá chừng",
    "nhìn phát là muốn thử liền",
    "ai không biết thì phí cuộc đời",
]


def _detect_topics(text):
    text_lower = text.lower()
    topics = []
    if re.search(r"(ai|chatgpt|gemini|claude|gpt)", text_lower):
        topics.append("ai")
    if re.search(r"(học|hoc|tutorial|edit video|dạy|day|course|series)", text_lower):
        topics.append("education")
    if re.search(r"(code|lập trình|programming|dev|developer|github|python|visual)", text_lower):
        topics.append("coding")
    if re.search(r"(ebook|sách|book|drive|tài liệu|tai lieu|pdf)", text_lower):
        topics.append("resource")
    if re.search(r"(thiết kế|design|creative|visual)", text_lower):
        topics.append("design")
    if re.search(r"(tiền|money|kiếm|kiem|thu nhập|income|rich|giàu)", text_lower):
        topics.append("money")
    if not topics:
        topics.append("general")
    return topics


def _build_segment(text, topics, index, total):
    hook = _HOOKS[index % len(_HOOKS)]
    filler = _FILLERS[index % len(_FILLERS)]

    if "ai" in topics:
        if index == 0:
            return f"{hook} AI bây giờ nó làm được mấy trò ảo ma luôn mày ơi!"
        elif index == total - 1:
            return f"Nói chung, có AI rồi thì mọi thứ nó dễ hơn hẳn luôn ấy. Biết tận dụng là lên trình liền nha!"
        else:
            return f"Mấy tools này xài một lần là nghiện luôn đó, {filler}."

    if "education" in topics:
        if index == 0:
            return f"{hook} mày đang tìm cách học edit video đúng không? Xem liền đi!"
        elif index == total - 1:
            return f"Học mỗi ngày một tí là tay nghề lên liền à nha. Cố lên mấy bồ ơi!"
        else:
            return f"Nội dung này dễ thấm lắm, {filler}."

    if "coding" in topics:
        if index == 0:
            return f"{hook} dân code bọn mình giờ có cả đống tools xịn xò luôn!"
        elif index == total - 1:
            return f"Chịu khó đọc doc với thực hành là trình độ tăng vèo vèo luôn ấy!"
        else:
            return f"Mấy cái này mà áp dụng được vào project là ngầu lòi luôn, {filler}."

    if "resource" in topics:
        if index == 0:
            return f"{hook} có cả kho tài liệu chất lượng cao miễn phí nữa nè!"
        elif index == total - 1:
            return f"Lưu lại liền đi mấy bồ, sau này xem lại vẫn còn xài được dài dài!"
        else:
            return f"Kho này mà để trôi qua thì phí quá trời luôn, {filler}."

    if index == 0:
        return f"{hook} mày thấy cái này chưa? Hay dữ thần luôn ấy!"
    elif index == total - 1:
        return f"Tóm lại thì nội dung này đáng để xem thử nha mấy bồ. Lưu về nghiền ngẫm dần dần!"
    else:
        return f"Pha này đáng để tìm hiểu thêm đó, {filler}."


def generate_commentary(texts, image_files):
    total = len(texts)
    commentaries = []
    for i, text in enumerate(texts):
        topics = _detect_topics(text)
        segment = _build_segment(text, topics, i, total)
        commentaries.append(segment)
    return commentaries
