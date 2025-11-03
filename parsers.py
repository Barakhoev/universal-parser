import json
import re
from xml.etree import ElementTree as ET

def detect_format(path, content=None):
    """Detect report type by filename / content heuristics."""
    name = path.lower()
    if name.endswith(".json"):
        if content and '"issues"' in content:
            return "sonarqube"
        if content and '"results"' in content and "bandit" in content.lower():
            return "bandit"
        # fallback json - try to inspect keys
        try:
            j = json.loads(content or "{}")
            if isinstance(j, dict) and "results" in j and any("bandit" in str(v).lower() for v in j.values()):
                return "bandit"
        except:
            pass
        return "json_generic"
    if name.endswith(".xml"):
        if "zap" in name or (content and "<OWASPZAP" in content.upper()) or (content and "<site>" in content and "vuln" in content):
            return "owasp_zap"
        if "jacoco" in name or (content and "<report" in content and "counter" in content):
            return "jacoco"
        return "xml_generic"
    if name.endswith(".txt") or name.endswith(".log"):
        # flake8 usually text with filename:line:col: code message
        if content and re.search(r'^[\w\./-]+:\d+:\d+:\s+\w+\d+', content, flags=re.M):
            return "flake8"
        return "text"
    if name.endswith(".html"):
        return "html"
    return "unknown"

# Parsers return list of findings: dict with keys:
# title, tool, severity (LOW/MEDIUM/HIGH/CRITICAL/INFO), file, line, detail, link

def parse_sonarqube(content):
    try:
        j = json.loads(content)
    except:
        return []
    issues = j.get("issues") or []
    out = []
    for it in issues:
        out.append({
            "title": it.get("message") or "issue",
            "tool": "sonarqube",
            "severity": it.get("severity") or "INFO",
            "file": it.get("component"),
            "line": it.get("line"),
            "detail": it.get("rule"),
            "link": it.get("url") or ""
        })
    return out

def parse_bandit(content):
    try:
        j = json.loads(content)
    except:
        return []
    out = []
    for r in j.get("results", []):
        out.append({
            "title": r.get("test_name") or "bandit_issue",
            "tool": "bandit",
            "severity": r.get("issue_severity","MEDIUM"),
            "file": r.get("filename"),
            "line": r.get("line_number"),
            "detail": r.get("issue_text"),
            "link": ""
        })
    return out

def parse_flake8(content):
    out = []
    # format: filename:line:col: CODE message
    import re
    for m in re.finditer(r'^([\w\./-]+):(\d+):\d+:\s+([A-Z]\d+)\s+(.*)$', content, flags=re.M):
        fname, line, code, msg = m.groups()
        out.append({
            "title": f"{code} {msg}",
            "tool": "flake8",
            "severity": "LOW",
            "file": fname,
            "line": int(line),
            "detail": code,
            "link": ""
        })
    return out

def parse_owasp_zap(content):
    out = []
    try:
        root = ET.fromstring(content)
    except:
        return out
    # simple traversal: look for alertitem elements
    for ai in root.findall(".//alertitem"):
        title = ai.findtext("alert") or "zap_alert"
        risk = ai.findtext("riskdesc") or "INFO"
        uri = ai.findtext("uri") or ""
        desc = ai.findtext("desc") or ""
        out.append({
            "title": title,
            "tool": "owasp_zap",
            "severity": risk.split()[0] if risk else "INFO",
            "file": uri,
            "line": None,
            "detail": desc,
            "link": ""
        })
    return out

def parse_jacoco(content):
    out = []
    try:
        root = ET.fromstring(content)
    except:
        return out
    # collect counters at package/class/method levels
    for counter in root.findall(".//counter"):
        typ = counter.get("type")
        missed = int(counter.get("missed", "0"))
        covered = int(counter.get("covered", "0"))
        out.append({
            "title": f"Coverage {typ}",
            "tool": "jacoco",
            "severity": "INFO",
            "file": None,
            "line": None,
            "detail": f"missed={missed}, covered={covered}",
            "link": ""
        })
    return out

def parse_generic_json(content):
    try:
        j = json.loads(content)
    except:
        return []
    # naive: try to find 'issues' or 'results'
    items = j.get("issues") or j.get("results") or []
    out = []
    for it in items:
        if isinstance(it, dict):
            out.append({
                "title": it.get("message") or it.get("title") or "item",
                "tool": "json_generic",
                "severity": it.get("severity") or it.get("level") or "INFO",
                "file": it.get("file") or it.get("filename"),
                "line": it.get("line"),
                "detail": json.dumps(it)[:400],
                "link": ""
            })
    return out

def parse(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    fmt = detect_format(path, content)
    if fmt == "sonarqube":
        return parse_sonarqube(content)
    if fmt == "bandit":
        return parse_bandit(content)
    if fmt == "flake8":
        return parse_flake8(content)
    if fmt == "owasp_zap":
        return parse_owasp_zap(content)
    if fmt == "jacoco":
        return parse_jacoco(content)
    if fmt == "json_generic":
        return parse_generic_json(content)
    # fallback: no findings
    return []
