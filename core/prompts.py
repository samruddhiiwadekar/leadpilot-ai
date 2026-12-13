def followup_prompt(lead: dict, channel: str = "Email", tone: str = "Friendly",
                    business: str = "a small business") -> str:
    label = lead.get("label") or "Unscored"
    strategy = {
        "Hot": "This lead is very likely to buy. Write a short, confident message "
               "that proposes a call or demo within 48 hours, plus a 3-point call script.",
        "Warm": "This lead is interested but not ready. Write a helpful nurture message "
                "that shares value (a tip or case study) and asks one easy question.",
        "Cold": "This lead has gone quiet. Write a gentle re-engagement message with a "
                "small incentive and an easy way to opt out.",
        "Unscored": "Write a friendly introductory follow-up that asks about their needs.",
    }[label if label in ("Hot", "Warm", "Cold") else "Unscored"]

    return f"""You are a sales assistant for {business}.
Write a {channel} follow-up message for this lead.

Lead details:
- Name: {lead.get('name')}
- Source: {lead.get('source')}
- Budget (INR): {lead.get('budget')}
- Stage: {lead.get('stage')}
- Lead score label: {label}

Tone: {tone}.
Strategy: {strategy}

Rules:
- Keep it under 120 words (for WhatsApp keep it under 60).
- For Email, include a subject line.
- Also suggest the best day and time to send it, with one line of reasoning.
- Do not invent facts about the business or the lead."""