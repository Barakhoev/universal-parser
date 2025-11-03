#!/usr/bin/env python3
"""
Minimal universal reporter.
Usage:
  python reporter.py <input_dir> --out report.html
"""
import os, sys, argparse, json
from parsers import parse
from datetime import datetime
import matplotlib.pyplot as plt
import base64

def collect_reports(indir):
    findings = []
    for root, dirs, files in os.walk(indir):
        for fn in files:
            path = os.path.join(root, fn)
            try:
                f = parse(path)
                for it in f:
                    it["source_file"] = os.path.relpath(path)
                    findings.append(it)
            except Exception as e:
                print("Error parsing", path, e)
    return findings

def severity_to_rank(s):
    s = (s or "").upper()
    order = {"CRITICAL":5,"BLOCKER":5,"HIGH":4,"MEDIUM":3,"LOW":2,"INFO":1}
    return order.get(s, 1)

def summarize(findings):
    total = len(findings)
    by_tool = {}
    by_sev = {}
    for f in findings:
        by_tool[f.get("tool")] = by_tool.get(f.get("tool"),0) + 1
        sev = (f.get("severity") or "INFO").upper()
        by_sev[sev] = by_sev.get(sev,0) + 1
    return {"total": total, "by_tool": by_tool, "by_sev": by_sev}

def make_charts(summary, outdir):
    os.makedirs(outdir, exist_ok=True)
    # Chart 1: by_tool bar
    tools = list(summary["by_tool"].keys())
    vals = [summary["by_tool"][t] for t in tools]
    if tools:
        plt.figure()
        plt.bar(range(len(tools)), vals)
        plt.xticks(range(len(tools)), tools, rotation=45, ha="right")
        plt.tight_layout()
        p1 = os.path.join(outdir, "by_tool.png")
        plt.savefig(p1)
        plt.close()
    # Chart 2: by_sev pie
    sevs = list(summary["by_sev"].keys())
    svals = [summary["by_sev"][s] for s in sevs]
    if sevs:
        plt.figure()
        plt.pie(svals, labels=sevs, autopct='%1.1f%%')
        plt.tight_layout()
        p2 = os.path.join(outdir, "by_sev.png")
        plt.savefig(p2)
        plt.close()
    return [p for p in [os.path.join(outdir, "by_tool.png"), os.path.join(outdir, "by_sev.png")] if os.path.exists(p)]

def img_to_datauri(path):
    with open(path, "rb") as f:
        b = f.read()
    import base64, mimetypes
    t = mimetypes.guess_type(path)[0] or "image/png"
    return f"data:{t};base64," + base64.b64encode(b).decode("ascii")

def generate_html(findings, summary, charts, outpath):
    # Load template
    tmpl_path = os.path.join(os.path.dirname(__file__), "templates", "report_template.html")
    with open(tmpl_path, "r", encoding="utf-8") as f:
        tmpl = f.read()
    # embed charts
    imgs = {os.path.basename(c): img_to_datauri(c) for c in charts}
    html = tmpl.replace("{{TOTAL}}", str(summary["total"]))
    html = html.replace("{{GENERATED_AT}}", datetime.utcnow().isoformat() + "Z")
    # build table rows
    rows = []
    for f in findings:
        rows.append("<tr><td>{t}</td><td>{tool}</td><td>{sev}</td><td>{file}</td><td>{line}</td><td>{src}</td></tr>".format(
            t=escape_html(str(f.get("title") or "")),
            tool=escape_html(str(f.get("tool") or "")),
            sev=escape_html(str(f.get("severity") or "")),
            file=escape_html(str(f.get("file") or "")),
            line=escape_html(str(f.get("line") or "")),
            src=escape_html(str(f.get("source_file") or ""))
        ))
    html = html.replace("{{TABLE_ROWS}}", "\n".join(rows))
    # insert charts if present
    html = html.replace("{{CHART_BY_TOOL}}", imgs.get("by_tool.png",""))
    html = html.replace("{{CHART_BY_SEV}}", imgs.get("by_sev.png",""))
    # insert summary details
    html = html.replace("{{SUMMARY_JSON}}", escape_html(json.dumps(summary, indent=2, ensure_ascii=False)))
    with open(outpath, "w", encoding="utf-8") as fh:
        fh.write(html)

def escape_html(s):
    return (s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\"","&quot;"))

# Notification helpers (examples; require real credentials)
def send_email_smtp(smtp_host, smtp_port, user, password, sender, recipients, subject, body_html):
    import smtplib, ssl
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(body_html, "html"))
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context) as s:
        s.login(user, password)
        s.sendmail(sender, recipients, msg.as_string())

def send_slack_webhook(webhook_url, text, attachments=None):
    # example - requires 'requests' or similar; here we provide a stub that prints
    payload = {"text": text}
    if attachments:
        payload["attachments"] = attachments
    print("Slack webhook payload (stub):", payload)
    # To actually send: import requests; requests.post(webhook_url, json=payload)

def send_telegram(token, chat_id, text):
    print("Telegram send stub:", token, chat_id, text)
    # To actually send: requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id":chat_id,"text":text})

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("indir")
    parser.add_argument("--out", default="report.html")
    args = parser.parse_args()
    findings = collect_reports(args.indir)
    summary = summarize(findings)
    charts = make_charts(summary, outdir="assets")
    generate_html(findings, summary, charts, outpath=args.out)
    print("Report generated:", args.out)

if __name__ == "__main__":
    main()
