from app.document_parsing.schemas import ParsedDocument, ParseStatus

def _has_garbage_text(text: str, threshold: float = 0.15) -> bool:
    """
    简单乱码判定：非英文、中文、常规标点、数字的异常字符占比超过阈值则判定乱码
    """
    if not text:
        return False
    import re
    # 允许：中文、大小写英文、数字、常用标点、换行空格
    valid_re = re.compile(r'[\u4e00-\u9fffA-Za-z0-9\s.,;:!?，。；：！？、|()（）\-\_]')
    invalid_chars = [c for c in text if not valid_re.match(c)]
    ratio = len(invalid_chars) / len(text)
    return ratio > threshold


def check_parsed_quality(doc: ParsedDocument) -> ParsedDocument:
    # 已经是失败类状态，直接返回，不再叠加质检
    skip_status = {ParseStatus.FAILED, ParseStatus.UNSUPPORTED, ParseStatus.NEED_OCR}
    if doc.status in skip_status:
        return doc

    quality_errors = []
    text_stripped = doc.text.strip()

    # 1. text 是否为空
    if not text_stripped:
        quality_errors.append("解析后的 text 为空")
    # 2. elements 是否为空
    if not doc.elements:
        quality_errors.append("elements 列表为空")
    # 3. text 长度过短，阈值可自行修改
    min_text_len = 30
    if len(text_stripped) < min_text_len:
        quality_errors.append(f"解析文本过短，长度小于 {min_text_len}")
    # 4. 乱码检查
    if text_stripped and _has_garbage_text(text_stripped):
        quality_errors.append("检测到疑似乱码内容")
    # 5. PDF 补充检查：PDF 无元素/文本很短，提示可能是扫描件（不覆盖解析器原生 need_ocr）
    if doc.file_type == ".pdf":
        if not doc.elements or len(text_stripped) < min_text_len:
            quality_errors.append("PDF 提取内容极少，有可能是扫描图片文件，需要评估 OCR")

    if quality_errors:
        doc.errors.extend(quality_errors)
        # 可选：如果原本是成功，降级为部分成功，按需打开
        # if doc.status == ParseStatus.SUCCESS:
        #     doc.status = ParseStatus.PARTIAL_SUCCESS

    return doc
