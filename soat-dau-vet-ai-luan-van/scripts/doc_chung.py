"""Hàm dùng chung cho nhiều mô-đun, không phụ thuộc mô-đun nào."""
import re
tok = lambda t: re.findall(r"[^\W\d_]+", t.lower())
