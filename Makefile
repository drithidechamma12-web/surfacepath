.PHONY: setup api worker ui test test-unit docker-up docker-down

setup:
	powershell -File scripts/setup.ps1

api:
	powershell -File scripts/start_api.ps1

worker:
	powershell -File scripts/start_worker.ps1

ui:
	powershell -File scripts/start_ui.ps1

test:
	powershell -File scripts/run_tests.ps1

test-unit:
	powershell -File scripts/run_tests.ps1 -Marker unit

docker-up:
	docker compose up --build

docker-down:
	docker compose down
