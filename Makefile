.PHONY: setup run-batch run-streaming test docker-up docker-down terraform-init terraform-plan terraform-apply clean

setup:
	python -m venv .venv
	.venv/Scripts/python -m pip install --upgrade pip
	.venv/Scripts/pip install -r requirements.txt

run-batch:
	python -m src.pipelines.batch_pipeline --config configs/local_config.yaml --events 5000

run-streaming:
	python -m src.pipelines.streaming_pipeline --config configs/local_config.yaml --events 1000 --micro-batch-size 100

test:
	pytest -q

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

terraform-init:
	cd terraform && terraform init

terraform-plan:
	cd terraform && terraform plan

terraform-apply:
	cd terraform && terraform apply

clean:
	powershell -NoProfile -Command "Remove-Item -Recurse -Force data/raw/*,data/cleaned/*,data/curated/*,data/analytics/* -ErrorAction SilentlyContinue"

