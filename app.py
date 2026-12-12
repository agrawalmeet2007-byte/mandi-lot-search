"""Local, read-only catalogue HTTP service."""
from datetime import datetime
import argparse
import hmac
import json
import os
import secrets
import sqlite3
import webbrowser
from contextlib import closing
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qsl,urlsplit,quote
from search import IST,page
from seed import ROOT,DATABASE,prepare,connect

class Handler(BaseHTTPRequestHandler):
    def log_date_time_string(self):
        return datetime.now(IST).strftime('%d/%m/%Y %H:%M:%S IST')

    def send(self,status,data,kind='application/json'):
        if kind=='application/json':
            data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        if status==401:
            self.send_header('WWW-Authenticate','Bearer')
        self.end_headers()
        self.wfile.write(data)

    def error(self,status,code,message):
        self.send(status,{'error':{'code':code,'message':message}})

    def do_GET(self):
        target=urlsplit(self.path)
        if target.path=='/':
            return self.send(200,(ROOT/'console.html').read_bytes(),'text/html')
        if target.path=='/openapi.json':
            return self.send(200,json.loads((ROOT/'docs/openapi.json').read_text()))
        if target.path=='/health':
            return self.send(200,{'status':'ready'})
        if target.path!='/v1/lots':
            return self.error(404,'not_found','Unknown endpoint')
        expected=b'Bearer '+self.server.access_key
        if not hmac.compare_digest(self.headers.get('Authorization','').encode(),expected):
            return self.error(401,'unauthorized','Provide a valid bearer token')
        try:
            pairs=parse_qsl(target.query,keep_blank_values=True,strict_parsing=True,max_num_fields=8)
            params=dict(pairs)
            if len(params)!=len(pairs):
                raise ValueError('Use each parameter only once')
            with closing(connect(self.server.database)) as db:
                result=page(db,params,self.server.cursor_key)
        except ValueError as exc:
            return self.error(400,'invalid_query',str(exc))
        except sqlite3.Error:
            return self.error(503,'storage_unavailable','Catalogue temporarily unavailable')
        self.send(200,result)

    def send_error(self,code,message=None,explain=None):
        if code==501:
            return self.error(405,'method_not_allowed','Use GET')
        self.error(code,'http_error',message or 'HTTP error')

def serve(database,port,key):
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.database=database
    server.access_key=key.encode()
    server.cursor_key=secrets.token_bytes(32)
    return server

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8090)
    parser.add_argument('--no-browser',action='store_true')
    args=parser.parse_args()
    key=os.environ.get('MANDI_TOKEN') or secrets.token_urlsafe(24)
    if not key.isascii() or not key.isprintable() or any(c.isspace() for c in key):
        parser.error('MANDI_TOKEN must use visible ASCII without spaces')
    print('Preparing the catalogue. The first run creates the database.',flush=True)
    prepare()
    with serve(DATABASE,args.port,key) as server:
        url=f'http://127.0.0.1:{server.server_port}/#'+quote(key,safe='')
        print('Local console (private session link):',url,flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
