.PHONY: install run app test lint docker

install:
	pip install -r requirements-dev.txt

run:
	python lowfield_mri.py

app:
	streamlit run app.py

test:
	pytest -v

lint:
	ruff check .

docker:
	docker build -t lowfield-mri-sim . && docker run -p 8501:8501 lowfield-mri-sim
