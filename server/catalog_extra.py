import os
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
BASE = os.path.dirname(os.path.abspath(__file__))
def setup(app):
    ex = {getattr(r,'path','') for r in app.routes}
    tpl = Jinja2Templates(directory=os.path.join(BASE,'templates'))
    async def learn(request: Request):
        try: return tpl.TemplateResponse(request,'learn.html',{})
        except TypeError: return tpl.TemplateResponse('learn.html',{'request':request})
    if '/learn' not in ex: app.add_api_route('/learn', learn, methods=['GET'])
