import json
import re
import os
from typing import Any

from langchain_core.messages import SystemMessage, HumanMessage

from app.core.llm import get_llm
from app.services.document_loader import parse_file

EXTRACT_PROMPT = """你是一个客户信息提取专家。从客户描述中提取结构化信息，返回 JSON 格式。

字段说明：
- customer_name: 客户姓名 (如未提到则用 "未知")
- age: 年龄 (数字，如未提到则 null)
- gender: 性别 (男/女, 如未提到则 null)
- education_level: 最高学历 (如: 初中, 高中, 中职/中专/技校, 大专, 本科, 硕士)
- education_status: 当前就读/毕业状态 (如: 初中在读, 高二在读, 高中毕业, 中职毕业, 专科毕业, 本科毕业, 已工作)
- target_country: 意向国家 (如: 新加坡, 德国, 英国, 澳大利亚)
- language_type: 语言种类 (如: 英语, 德语, 无)
- language_level: 语言水平描述 (如: 雅思6.5, 德语B1, 英语四级, 基础)
- family_economics: 家庭经济状况 (如: 优越, 中等, 一般, 困难)
- annual_budget: 可承担的每年费用描述 (如: 25-30万, 10-15万, 无)
- overseas_purpose: 出国目的 (多个用逗号分隔，如: 升学, 就业, 移民)
- personal_traits: 个人特质 (多个用逗号分隔，如: 动手能力强, 逻辑思维强, 善于沟通)
- has_overseas_intent: 是否有出国留学意愿 (true/false, 根据描述推断)
- learning_attitude: 学习态度 (如: 积极, 一般, 愿意参加线下培训)
- background_info: 其他未涵盖的背景信息

只返回 JSON，不要其他内容。"""

MATCH_PROMPT = """你是一个留学项目匹配专家。根据客户画像，对照以下两个产品的详细规则进行匹配分析。

========================================
产品一：新加坡国际本硕升学计划
========================================

【基本属性 — 年龄与学历分赛道】

规则：
1. 初中毕业生（年龄14-16岁）→ 适合"2+2新加坡定向培养本科班"或"2+2+1本硕连读"
2. 高二在读/应往届高中毕业/中职中技同等学历（年龄16-19岁）→ 适合"0.5/1+2新加坡定向培养本科班"或"0.5/1+2+1本硕连读"
3. 职高/中专/中职/技校学生（年龄满17岁）→ 适合"6+6酒店运营大专就业班"或"9+6航空运营大专就业班"
4. 国内专科毕业生 → 适合"一年制专升本"
5. 国内本科毕业生 → 适合"一年制本升硕"
6. 大专学历（职高/中专/中职/技校毕业获得的大专）→ 适合"6+6酒店运营大专就业班"或"9+6航空运营大专就业班"

注意：按年龄和学历确定最匹配的赛道后，再给出评分。

【地域属性】
- 全国招生，无明显地域限制

【社会属性 — 家庭经济】
- 四年学费总计约30-31万人民币
- 0.5/1+2国际本科班约25-26万人民币
- 存在公费0学费留学可能
- 适合中等及以上收入家庭

【社会属性 — 教育需求】
- 升学需求：初中→本科/硕士，高中→本科，专科/本科→更高学历
- 就业需求：酒店/航空就业班强调带薪实习+就业推荐

【社会属性 — 入学能力】
- 入学门槛低，有笔试（英语+心理测评）和面试（英语口语+沟通能力）

【其他属性】
- 需要具备出国留学意愿
- 对"一带一路"政策有关注度更佳

评分维度(每项0-100，加权平均)：
A. 年龄学历匹配度 — 年龄和学历是否落入某一赛道的范围（权重 30%）
B. 经济匹配度 — 家庭经济能否覆盖对应费用（权重 25%）
C. 目的匹配度 — 是否有升学或就业需求（权重 20%）
D. 语言能力匹配度 — 英语基础是否适合入学测试（权重 15%）
E. 留学意愿匹配度 — 是否有明确出国意愿（权重 10%）

评分标准：
- ≥80：强烈推荐
- 60-79：推荐
- 40-59：待确认
- <40：不匹配

========================================
产品二：中德精英人才共建计划
========================================

【基本属性】
- 年龄：18-35岁
- 学历：高中及以上学历

【社会属性 — 职业需求】
- 就业导向：项目保就业，完成培训考取职业资格证书后可签正式合同，薪资可观
- 升学需求：完成培训可申请德国大学，免德福、免APS审核
- 移民需求：工作两年后可申请德国永居

【社会属性 — 技能需求】
- 动手能力强：德国职业教育注重实践培训
- 逻辑思维强：需要理解和解决实际问题的能力

【社会属性 — 语言能力】
- 需要在国内考取德语B1后才能匹配德国企业并面试
- 需要有一定的德语学习能力和表达能力

【社会属性 — 家庭背景与经济状况】
- 项目提供银行全额低息贷款和全程保姆式服务
- 免学费、享补贴
- 适合经济条件有限但追求高性价比的人群
- 但需要家庭支持（生活费用）

【其他属性】
- 需要具备出国留学意愿
- 对德国职业教育/移民政策有关注更佳
- 愿意参加线下封闭式实训，接受严格管理和培训

评分维度(每项0-100，加权平均)：
A. 年龄学历匹配度 — 年龄18-35且高中以上（权重 25%）
B. 职业需求匹配度 — 是否有就业/升学/移民需求（权重 25%）
C. 个人特质匹配度 — 动手能力/逻辑思维（权重 20%）
D. 语言潜力匹配度 — 是否有德语学习意愿或基础（权重 20%）
E. 学习态度匹配度 — 是否愿意接受线下封闭式培训（权重 10%）

评分标准：
- ≥80：强烈推荐
- 60-79：推荐
- 40-59：待确认
- <40：不匹配

========================================
客户画像：
{profile}

========================================
请分析并返回 JSON 格式（只返回 JSON，不要其他内容）：

{{
    "match_score": 总体评分(0-100),
    "match_result": "强烈推荐/推荐/待确认/不匹配",
    "judge_reason": "详细的匹配分析说明，包含两个产品各自的优劣势分析",
    "recommended_products": [
        {{
            "product_name": "新加坡国际本硕升学计划",
            "score": 评分(0-100),
            "result": "强烈推荐/推荐/待确认/不匹配",
            "matched_track": "匹配的具体赛道名称，如2+2新加坡定向培养本科班",
            "track_reason": "为什么匹配这个赛道",
            "analysis": "各维度分析详情"
        }},
        {{
            "product_name": "中德精英人才共建计划",
            "score": 评分(0-100),
            "result": "强烈推荐/推荐/待确认/不匹配",
            "matched_track": null,
            "track_reason": null,
            "analysis": "各维度分析详情"
        }}
    ]
}}"""


def extract_profile(content: str) -> dict:
    llm = get_llm(temperature=0.1, streaming=False)
    messages = [
        SystemMessage(content=EXTRACT_PROMPT),
        HumanMessage(content=content),
    ]
    response = llm.invoke(messages)
    text = response.content.strip()
    if text.startswith("```"):
        text = re.sub(r"```(?:json)?", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"customer_name": content[:10], "background_info": content}


def judge_customer(content: str) -> dict:
    profile = extract_profile(content)

    llm = get_llm(temperature=0.2, streaming=False)
    messages = [
        SystemMessage(content=MATCH_PROMPT.format(profile=json.dumps(profile, ensure_ascii=False))),
        HumanMessage(content="请根据以上客户画像进行项目匹配分析"),
    ]
    response = llm.invoke(messages)
    text = response.content.strip()
    if text.startswith("```"):
        text = re.sub(r"```(?:json)?", "", text).strip()
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        result = {
            "match_score": 50,
            "match_result": "待确认",
            "judge_reason": "无法完成自动研判，请人工复核",
            "recommended_products": [],
        }

    return {
        "customer_name": profile.get("customer_name", "未知"),
        "profile": profile,
        **result,
    }


def parse_customer_file(file_path: str) -> list[dict[str, str]]:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".xlsx":
        return _parse_excel_entries(file_path)
    name, content = parse_file(file_path)
    if not content:
        return []
    return [{"name": name, "content": content}]


def _parse_excel_entries(file_path: str) -> list[dict[str, str]]:
    import openpyxl
    wb = openpyxl.load_workbook(file_path, read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    if not rows:
        return []
    headers = [str(h).strip() if h else f"col_{i}" for i, h in enumerate(rows[0])]
    entries = []
    for row in rows[1:]:
        if not any(c is not None for c in row):
            continue
        row_dict = {}
        for i, val in enumerate(row):
            key = headers[i] if i < len(headers) else f"col_{i}"
            if val is not None:
                row_dict[key] = str(val)
        if row_dict:
            name = row_dict.get("姓名") or row_dict.get("name") or row_dict.get("客户姓名") or f"客户{len(entries)+1}"
            content = "，".join(f"{k} {v}" for k, v in row_dict.items())
            entries.append({"name": name, "content": content})
    return entries


LEAD_EXTRACT_PROMPT = """你是一个客户信息提取助手。从以下对话内容中提取客户的关键信息。
返回 JSON 格式（只返回 JSON，不要其他内容）：

字段说明：
- customer_name: 客户姓名（如未提到则 null）
- phone: 手机号码（如未提到则 null）
- education: 学历（如: 高中, 本科, 硕士, 如未提到则 null）
- target_country: 意向国家（如未提到则 null）
- target_project: 意向项目/专业（如未提到则 null）

提取规则：
- 只从用户明确提供的信息中提取，不要推测
- 如果某字段信息不足，设为 null
- 如果完全没有提取到任何有用信息，返回 {"customer_name": null}"""


def extract_lead_from_conversation(user_messages: list[str]) -> dict | None:
    text = "\n".join(user_messages)
    llm = get_llm(temperature=0.1, streaming=False)
    messages = [
        SystemMessage(content=LEAD_EXTRACT_PROMPT),
        HumanMessage(content=text),
    ]
    try:
        response = llm.invoke(messages)
        content = response.content.strip()
        if content.startswith("```"):
            content = re.sub(r"```(?:json)?", "", content).strip()
        result = json.loads(content)
        if result.get("customer_name"):
            return result
    except Exception:
        pass
    return None
