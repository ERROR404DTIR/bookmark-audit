#!/usr/bin/env python3
"""Audit Netscape-format bookmark exports without network requests."""
import argparse, json, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

class Bookmarks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.items=[]; self.current=None; self.in_anchor=False
    def handle_starttag(self,tag,attrs):
        if tag.lower()=="a":
            self.current=dict(attrs); self.current["title"]=""; self.in_anchor=True
    def handle_data(self,data):
        if self.in_anchor and self.current is not None: self.current["title"]+=data
    def handle_endtag(self,tag):
        if tag.lower()=="a" and self.current is not None:
            self.items.append(self.current); self.current=None; self.in_anchor=False

def normalize(url):
    try:
        p=urlsplit(url.strip())
        if p.scheme not in {"http","https"} or not p.hostname: return None
        host=p.hostname.lower()
        port=f":{p.port}" if p.port and not ((p.scheme=="http" and p.port==80) or (p.scheme=="https" and p.port==443)) else ""
        path=p.path or "/"
        return urlunsplit((p.scheme.lower(),host+port,path,p.query,""))
    except ValueError: return None

def audit(items):
    seen={}; duplicates=[]; invalid=[]; untitled=[]
    for i,item in enumerate(items,1):
        url=item.get("href","").strip(); title=item.get("title","").strip(); key=normalize(url)
        if not title: untitled.append(i)
        if not key: invalid.append({"index":i,"url":url})
        elif key in seen: duplicates.append({"first":seen[key],"duplicate":i,"url":url})
        else: seen[key]=i
    return {"total":len(items),"unique":len(seen),"duplicates":duplicates,"invalid_urls":invalid,"untitled":untitled}

def export_clean(items):
    seen=set(); rows=['<!DOCTYPE NETSCAPE-Bookmark-file-1>','<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">','<TITLE>Bookmarks</TITLE>','<H1>Bookmarks</H1>','<DL><p>']
    from html import escape
    for item in items:
        url=item.get("href","").strip(); key=normalize(url)
        if not key or key in seen: continue
        seen.add(key); title=item.get("title","").strip() or url
        rows.append(f'<DT><A HREF="{escape(url,quote=True)}">{escape(title)}</A>')
    rows.append("</DL><p>")
    return "\n".join(rows)+"\n"

def self_test():
    sample='<DL><p><DT><A HREF="https://example.test">Example</A><DT><A HREF="https://example.test/">Again</A><DT><A HREF="file:///tmp/x">Local</A></DL>'
    parser=Bookmarks(); parser.feed(sample); r=audit(parser.items)
    assert r["total"]==3 and len(r["duplicates"])==1 and len(r["invalid_urls"])==1
    assert "Example" in export_clean(parser.items)
    print("Self-test passed.")

def main():
    p=argparse.ArgumentParser(description="Audit a browser bookmark HTML export")
    p.add_argument("file",nargs="?",type=Path); p.add_argument("--clean",type=Path)
    p.add_argument("--json",action="store_true"); p.add_argument("--self-test",action="store_true"); a=p.parse_args()
    if a.self_test: self_test(); return 0
    if not a.file: p.error("provide an exported bookmarks HTML file")
    try:
        parser=Bookmarks(); parser.feed(a.file.read_text(encoding="utf-8-sig")); report=audit(parser.items)
        if a.clean: a.clean.write_text(export_clean(parser.items),encoding="utf-8")
    except OSError as e: print(f"bookmark-audit: {e}",file=sys.stderr); return 2
    print(json.dumps(report,indent=2) if a.json else f'{report["total"]} bookmarks · {report["unique"]} unique · {len(report["duplicates"])} duplicate(s)')
    return 1 if report["invalid_urls"] else 0
if __name__=="__main__": raise SystemExit(main())
