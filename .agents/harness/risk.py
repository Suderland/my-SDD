"""Risk is additive, independent of primary task and phase."""
import re
import unicodedata
from common import HarnessError, read_json, within, valid_id

SIGNALS = {
    "authentication": r"auth|authentication|autentic\w*|login|signup|cadastro|senha\w*|password\w*|mfa|otp",
    "authorization": r"access|autoriz\w*|authoriz\w*|permiss\w*|tenant\w*|idor|admin|acesso|rbac|rls",
    "session-management": r"session\w*|sessao|sessoes|cookie\w*|jwt|logout|csrf",
    "data-protection": r"cpf|privacidade|dados (?:pessoais|de usuarios?)|pii|token\w*|secret\w*|segredo\w*|criptograf\w*",
    "database-security": r"banco de dados|database|sql|postgres\w*|supabase|redis|migration\w*|migracao|rls",
    "input-validation": r"validacao|injection|injecao|ssrf|xss|traversal",
    "api-security": r"apis?|endpoints?|graphql|webhooks?|cors|rotas?",
    "file-upload": r"uploads?|anexos?|envio de arquivos?",
    "rate-limiting": r"rate limit\w*|abuso|throttl\w*|brute force",
    "supply-chain": r"dependenc\w*|supply chain|lockfile|sbom",
    "security-headers": r"headers?|csp|hsts",
    "logging-monitoring": r"logs?|logging|telemetria|monitoramento",
    "payment-security": r"pagamento\w*|payment\w*|checkout|pix|cobranca\w*|billing",
    "deployment-security": r"deploy\w*|implantacao|ci/cd|producao",
    "threat-modeling": r"security|seguranca|threat\w*|ameaca\w*",
}
REQUIRES = {
    "authentication": ["session-management", "rate-limiting"],
    "payment-security": ["api-security", "authorization"],
    "api-security": ["input-validation", "authorization"],
    "file-upload": ["input-validation", "rate-limiting"],
    "database-security": ["data-protection"],
    "deployment-security": ["supply-chain"],
}


def normalized(text):
    return unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()


def controls(task="", extra=(), sensitive=False):
    text = normalized(task)
    found = set(extra)
    if found - SIGNALS.keys():
        raise HarnessError("Unknown security control")
    found.update(k for k, pattern in SIGNALS.items() if re.search(r"\b(?:" + pattern + r")\b", text))
    if sensitive and not found:
        found.add("threat-modeling")
    pending = list(found)
    while pending:
        for child in REQUIRES.get(pending.pop(), []):
            if child not in found:
                found.add(child)
                pending.append(child)
    return sorted(found)


def declared(root, feature, requirement, config):
    if not requirement:
        return []
    if not feature:
        raise HarnessError("--requirement requires --feature")
    p = f".agents/specs/features/{valid_id(feature)}/STATE.json"
    info = read_json(within(root, p))["requirements"][valid_id(requirement)]
    return [*config["security"]["requirements"].get(requirement, []),
            *info.get("workflow", {}).get("controls", [])]
