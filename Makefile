.PHONY: setup start stop sample pipeline test api dashboard
setup:
	powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
start:
	docker compose up -d postgres
stop:
	docker compose stop
sample:
	.venv/Scripts/commercepulse.exe generate-sample
pipeline:
	powershell -ExecutionPolicy Bypass -File scripts/run_pipeline.ps1
test:
	powershell -ExecutionPolicy Bypass -File scripts/run_tests.ps1
api:
	.venv/Scripts/uvicorn.exe apps.api.main:app --reload
dashboard:
	.venv/Scripts/streamlit.exe run apps/dashboard/Home.py

