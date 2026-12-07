# REC static candidate
From repository root: docker build -f frontend/Dockerfile.demo -t agri360-demo frontend
Run: docker run --rm -p 127.0.0.1:8081:8080 agri360-demo
Open http://127.0.0.1:8081/ and check /healthz.
Static fictional demo only. No live authentication or data. No external deployment authorized.
