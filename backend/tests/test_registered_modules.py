import os
import subprocess
import sys

def test_registered_routes():
    env=dict(os.environ,AGRI_ENABLE_CONNECTED_API="1")
    code="""from app.main import app
paths=app.openapi()['paths']
for path,methods in {'/api/v1/cooperatives':['get','post'],'/api/v1/herds':['get','post'],'/api/v1/cooperatives/{cooperative_id}/members':['post'],'/api/v1/market/listings':['get','post'],'/api/v1/market/observations':['get','post']}.items():
    assert all(m in paths[path] for m in methods),path
"""
    subprocess.run([sys.executable,"-c",code],env=env,check=True)
