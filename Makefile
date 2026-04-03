run-docker-compose:
	uv sync
	docker compose up --build

stop-docker-compose:
	docker compose down

restart-docker-compose:
	docker compose down
	docker compose up --build

clean-docker-compose:
	docker compose down
	docker compose rm -f
	
clean-notebook-outputs:
	jupyter nbconvert --clear-output --inplace notebooks/*/*.ipynb
