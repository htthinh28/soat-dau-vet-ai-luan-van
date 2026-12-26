"""Danh sách tên công cụ AI dùng chung cho mọi quy tắc. Có AI mới thì chỉ thêm ở đây.
Bỏ các tên trùng từ thường hoặc tên riêng nếu đứng một mình: Kimi, Llama, Poe, Manus, MiniMax, o1, o3 (ozon), GPT (men gan), xAI (AI giải thích được).
Các tên trần đó vẫn bị chặn khi đứng ở ô họ tên người đọc, người chạy (nguoi_ten.py)."""
import json as _json, os as _os, re as _re
# Đơn vị tự thêm AI mới vào assets/ten_ai_bo_sung.json, không phải sửa mã: ten (tên), utm (giá trị utm_source), phien (tên miền trang chat), ma_may (chuỗi mã máy).
_p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'assets', 'ten_ai_bo_sung.json')
try:
    with open(_p, encoding='utf-8') as _f: _B = _json.load(_f)
except OSError: _B = {}
except ValueError as _e: raise SystemExit(f'assets/ten_ai_bo_sung.json không phải JSON hợp lệ: {_e}')
_them = lambda k: ''.join('|' + _re.escape(str(z).strip()) for z in _B.get(k) or [] if len(str(z).strip()) >= 3)  # tên quá ngắn dễ trùng từ thường nên bỏ
TEN = (r'(?:ChatGPT\d*|GPT-?\d[\w.]*|o[134]-(?:mini|pro|preview|high)|OpenAI(?: o\d)?|(?:Google )?Gemini|Google Bard|Bard AI|NotebookLM|Claude|Anthropic|(?:Microsoft |GitHub )?Copilot|Bing (?:Chat|AI)|Perplexity(?: AI)?|DeepSeek|Grok'
       r'|Meta AI|Llama[- ]?\d[\w.]*|Mistral (?:AI|Large|Small|Medium)|Le Chat Mistral|Qwen[\w.-]*|Tongyi|Kimi (?:AI|K\d[\w.]*)|Moonshot AI|Doubao|ERNIE Bot|Hunyuan|Yuanbao|MiniMax AI|ChatGLM|GLM-\d[\w.]*|Z\.ai'
       r'|Manus AI|Poe AI|Jasper AI|Jenni(?: AI|\.ai)|QuillBot|Monica AI|Character\.AI|PhoGPT|ViGPT|Zalo AI|FPT\.?AI' + _them('ten') + ')')
# tham số utm_source mà công cụ AI tự gắn khi đưa liên kết
UTM = r'(?:chatgpt|openai|copilot|bing_?chat|perplexity|claude|gemini|notebooklm|deepseek|grok|meta_?ai|mistral|qwen|kimi|doubao|manus|z\.ai' + _them('utm') + ')'
# phiên trò chuyện của từng trang; chỉ tính khi có mã phiên, trang chủ của công cụ không tính
PHIEN = (r'(?:chat\.qwen(?:lm)?\.ai|(?:www\.)?kimi\.(?:com|ai)|kimi\.moonshot\.cn|(?:www\.)?doubao\.com|chat\.mistral\.ai|(?:www\.)?meta\.ai|poe\.com|chat\.z\.ai|chatglm\.cn|manus\.im|yuanbao\.tencent\.com|yiyan\.baidu\.com|huggingface\.co/chat|aistudio\.google\.com' + _them('phien') + ')'
         r'/(?:app/|a/)?(?:s|c|r|t|share|shared|chat|thread|prompts|conversation)/[\w-]{6,}')
MA_MAY = _them('ma_may')
