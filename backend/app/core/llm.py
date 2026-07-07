from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from app.core.config import settings
from app.services.knowledge_service import get_knowledge_context
from app.core.agent import AgentConfig, get_agent


def get_llm(temperature: float = 0.7, streaming: bool = False) -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.LLM_MODEL,
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_API_BASE,
        temperature=temperature,
        streaming=streaming,
    )


def _build_messages(
    user_message: str,
    history: list[dict] | None = None,
    agent: AgentConfig | None = None,
) -> list:
    agent = agent or get_agent("customer_service")
    context = get_knowledge_context(user_message, allowed_categories=agent.allowed_categories or None)

    system_content = agent.system_prompt + "\n\n"

    if context:
        system_content += (
            "请参考以下知识库内容回答用户问题。如果知识库中有相关信息，请优先使用并提供准确答案；"
            "如果知识库内容不足以回答，请结合你自己的知识补充，并说明哪些信息来自知识库。\n\n"
            f"===== 知识库参考 =====\n{context}\n"
            "=====================\n"
        )
    system_content += (
        "请用中文回答，保持亲切专业的语气。如果遇到不确定的信息，请坦诚告知用户。\n\n"
        "【通用格式要求】\n"
        "1. 不使用 # * - ` > 等 Markdown 语法符号\n"
        "2. 小标题用【】标注，如【项目介绍】\n"
        "3. 适当使用表情符号（emoji），但不宜过度\n"
        "4. 段落短小精炼，每个段落不超过5行\n"
        "5. 数据和价格用数字表示（如 30万、80分）\n"
        "6. 列表用文字叙述或用序号 1. 2. 3. 呈现\n"
        "7. 关键结论或评分可以加粗表达\n"
        "8. 回复末尾不需要署名"
    )

    system_prompt = SystemMessage(content=system_content)
    messages = [system_prompt]

    if history:
        for msg in history[-20:]:
            if msg.get("role") == "user":
                messages.append(HumanMessage(content=msg.get("content", "")))
            elif msg.get("role") == "assistant":
                messages.append(AIMessage(content=msg.get("content", "")))

    messages.append(HumanMessage(content=user_message))
    return messages


def get_ai_response(
    user_message: str,
    history: list[dict] | None = None,
    agent: AgentConfig | None = None,
) -> str:
    from app.core.content_safety import check_content, filter_response
    safe, reason = check_content(user_message)
    if not safe:
        return f"抱歉，您的输入{reason}，请重新表述。"
    llm = get_llm(streaming=False)
    messages = _build_messages(user_message, history, agent)
    response = llm.invoke(messages)
    return filter_response(response.content)
