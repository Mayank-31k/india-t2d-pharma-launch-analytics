"""Build a source-control-friendly Power BI Project starter and semantic model."""

from pathlib import Path
import json
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
POWERBI = ROOT / "powerbi"
REPORT = POWERBI / "India_T2D_Launch.Report"
MODEL = POWERBI / "India_T2D_Launch.SemanticModel"

TABLE_FILES = {
    "State Market": ROOT / "data/processed/state_market.csv",
    "HCP Universe": ROOT / "data/processed/hcp_universe.csv",
    "Forecast": ROOT / "data/processed/forecast_state_monthly.csv",
    "Budget": ROOT / "data/processed/budget_allocation.csv",
    "Pilot Scorecard": ROOT / "data/processed/pilot_scorecard.csv",
    "Scenario Assumptions": ROOT / "data/processed/scenario_assumptions.csv",
    "Model Evaluation": ROOT / "models/model_evaluation.csv",
}


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def dtype_name(series):
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_integer_dtype(series):
        return "int64"
    if pd.api.types.is_numeric_dtype(series):
        return "double"
    return "string"


def build_table(name, path):
    df = pd.read_csv(path)
    columns = []
    for col in df.columns:
        item = {"name": col, "dataType": dtype_name(df[col]), "sourceColumn": col}
        if "_pct" in col or col in {"wmape", "mape", "access_probability", "adoption_propensity"}:
            item["formatString"] = "0.0%" if df[col].dropna().abs().max() <= 1 else "0.0"
        elif "budget" in col and pd.api.types.is_numeric_dtype(df[col]):
            item["formatString"] = "₹#,0"
        columns.append(item)
    rel = path.relative_to(ROOT).as_posix()
    expression = [
        "let",
        f'    Source = Csv.Document(File.Contents(RepoRoot & "{rel}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])",
        "in",
        "    PromotedHeaders",
    ]
    return {
        "name": name,
        "columns": columns,
        "partitions": [{"name": name, "mode": "import", "source": {"type": "m", "expression": expression}}],
    }


def main():
    report_definition = REPORT / "definition"
    page_root = report_definition / "pages"
    page_names = [
        ("ExecutiveOverview", "Executive overview"),
        ("GeographyHCP", "Geography & HCP prioritisation"),
        ("ForecastBudget", "Forecast, budget & risk"),
    ]
    write_json(POWERBI / "India_T2D_Launch.pbip", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": "India_T2D_Launch.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })
    write_json(REPORT / "definition.pbir", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../India_T2D_Launch.SemanticModel"}},
    })
    write_json(report_definition / "version.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "1.0.0",
    })
    write_json(report_definition / "report.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/1.0.0/schema.json",
        "layoutOptimization": "None",
        "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": "5.55", "type": "SharedResources"}},
        "annotations": [{"name": "defaultPage", "value": "ExecutiveOverview"}],
    })
    write_json(page_root / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p[0] for p in page_names],
        "activePageName": "ExecutiveOverview",
    })
    for name, display in page_names:
        write_json(page_root / name / "page.json", {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json",
            "name": name,
            "displayName": display,
            "displayOption": "FitToPage",
            "width": 1280,
            "height": 720,
        })

    write_json(MODEL / "definition.pbism", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "1.0",
        "settings": {},
    })
    model = {
        "name": "India_T2D_Launch",
        "compatibilityLevel": 1601,
        "model": {
            "culture": "en-US",
            "sourceQueryCulture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "expressions": [{
                "name": "RepoRoot",
                "kind": "m",
                "expression": json.dumps(str(ROOT.resolve()).replace("\\", "/") + "/"),
                "annotations": [{"name": "PBI_NavigationStepName", "value": "Navigation"}],
            }],
            "tables": [build_table(name, path) for name, path in TABLE_FILES.items()],
            "annotations": [{"name": "PBI_QueryOrder", "value": json.dumps(list(TABLE_FILES))}],
        },
    }
    write_json(MODEL / "model.bim", model)
    print(f"Built PBIP starter at {POWERBI / 'India_T2D_Launch.pbip'}")


if __name__ == "__main__":
    main()
