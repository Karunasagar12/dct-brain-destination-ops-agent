from __future__ import annotations

from app.config import settings


def llm_available() -> bool:
    return bool(settings.openai_api_key or settings.azure_openai_endpoint or settings.openrouter_api_key)


def _fallback(action_type: str, case: dict, evidence: list[dict]) -> str:
    ev = "\n".join(f"- {item.get('summary', item.get('route_name', 'Evidence'))}" for item in evidence)
    if action_type == "partner_alert":
        return f"DCT partner alert: {case['title']} is rated {case['severity']} confidence {case['confidence']}. Please advise concierge/front-desk teams to guide visitors toward designated pickup zones and allow extra travel time.\n\nEvidence:\n{ev}"
    if action_type == "faq_update":
        return "Suggested concierge FAQ: After major Yas Island events, visitors should use designated pickup zones, expect possible outbound delays, and check transport options before leaving the venue. Hotel guests travelling to Corniche should allow additional time."
    return f"Executive brief: {case['title']} detected for {case['affected_area']}. Confidence {case['confidence']}. Recommended owner: {case['recommended_owner']}. Evidence:\n{ev}\nNext step: approve visitor guidance and monitor route recovery."


def draft_with_template(action_type: str, case: dict, evidence: list[dict]) -> str:
    if not llm_available() or not settings.use_live_apis:
        return _fallback(action_type, case, evidence)
    try:
        from openai import OpenAI
        if settings.azure_openai_endpoint:
            if settings.azure_openai_api_key:
                client = OpenAI(base_url=settings.azure_openai_endpoint, api_key=settings.azure_openai_api_key)
            else:
                from azure.identity import DefaultAzureCredential, get_bearer_token_provider
                token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
                client = OpenAI(base_url=settings.azure_openai_endpoint, api_key=token_provider)
            model = settings.azure_openai_model
        elif settings.openrouter_api_key:
            client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=settings.openrouter_api_key)
            model = "openai/gpt-4o-mini"
        else:
            client = OpenAI(api_key=settings.openai_api_key)
            model = "gpt-4o-mini"
        prompt = f"Draft a concise {action_type} for a DCT tourism operations case. Case: {case}. Evidence: {evidence}. Use governed, non-alarmist language."
        resp = client.chat.completions.create(model=model, messages=[{"role":"user","content":prompt}], temperature=0.2)
        return resp.choices[0].message.content or _fallback(action_type, case, evidence)
    except Exception:
        return _fallback(action_type, case, evidence)
