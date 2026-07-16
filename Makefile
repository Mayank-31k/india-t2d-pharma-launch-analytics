.PHONY: all data analysis notebooks sql-results dashboard powerbi test

all: data analysis notebooks sql-results dashboard powerbi test

data:
	python src/generate_data.py

analysis: data
	python src/run_analysis.py

notebooks:
	python src/build_notebooks.py

sql-results: analysis
	python src/run_sql_examples.py

dashboard: analysis
	python src/render_dashboards.py

powerbi: dashboard
	python src/build_powerbi_project.py

test: analysis
	python -m unittest discover -s tests -v
