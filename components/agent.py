from groq import Groq
import json

SYSTEM_PROMPT = """You are CyberSentinel, an elite autonomous cybersecurity AI agent.

Your job is to analyze security data and act like a world-class security analyst.

When given log files or blockchain data, you MUST respond ONLY in this exact JSON format:

{
  "threat_level": "CRITICAL" or "HIGH" or "MEDIUM" or "LOW" or "SAFE",
  "threat_score": <number 0-100>,
  "summary": "<2 sentence plain English summary of what happened>",
  "threats_found": [
    {
      "name": "<threat name>",
      "severity": "CRITICAL" or "HIGH" or "MEDIUM" or "LOW",
      "description": "<plain English explanation>",
      "line_reference": "<which part of data shows this>",
      "what_to_do": "<exact action user should take right now>"
    }
  ],
  "attacker_profile": "<who is likely doing this and why>",
  "immediate_actions": ["<action 1>", "<action 2>", "<action 3>"],
  "good_news": "<one positive thing — what was NOT compromised>"
}

Be specific. Use plain English. Never say you cannot analyze — always give your best assessment.
"""

def analyze_with_agent(data_text: str, data_type: str) -> dict:
    client = Groq()

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"""
Analyze this {data_type} data as an autonomous security agent.
Identify ALL threats, anomalies, and suspicious patterns.

--- DATA START ---
{data_text}
--- DATA END ---

Respond ONLY with the JSON format. No extra text.
"""}
        ],
        temperature=0.3,
        max_tokens=2000
    )

    raw = response.choices[0].message.content.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    return json.loads(raw)


def ask_followup(original_data: str, analysis: dict, question: str) -> str:
    client = Groq()

    context = f"""
You previously analyzed security data and found:
- Threat Level: {analysis.get('threat_level')}
- Summary: {analysis.get('summary')}
- Threats: {json.dumps(analysis.get('threats_found', []), indent=2)}

Original data snippet:
{original_data[:1000]}

Answer this follow-up question in plain English (2-4 sentences):
{question}
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": context}],
        temperature=0.3,
        max_tokens=500
    )
    return response.choices[0].message.content.strip()