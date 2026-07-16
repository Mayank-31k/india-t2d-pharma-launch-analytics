// Create one query per block and update DataRoot to your cloned repository.
// Power BI Desktop > Transform data > New source > Blank query > Advanced editor.

// Parameter query: DataRoot
"C:\\UPDATE_PATH\\india-t2d-pharma-launch-analytics\\"

// Query: State Market
let
    Source = Csv.Document(File.Contents(DataRoot & "data\\processed\\state_market.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    PromotedHeaders

// Query: HCP Universe
let
    Source = Csv.Document(File.Contents(DataRoot & "data\\processed\\hcp_universe.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    PromotedHeaders

// Query: Forecast
let
    Source = Csv.Document(File.Contents(DataRoot & "data\\processed\\forecast_state_monthly.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    PromotedHeaders

// Query: Budget
let
    Source = Csv.Document(File.Contents(DataRoot & "data\\processed\\budget_allocation.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    PromotedHeaders

// Query: Pilot Scorecard
let
    Source = Csv.Document(File.Contents(DataRoot & "data\\processed\\pilot_scorecard.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    PromotedHeaders

// Query: Scenario Assumptions
let
    Source = Csv.Document(File.Contents(DataRoot & "data\\processed\\scenario_assumptions.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    PromotedHeaders

// Query: Model Evaluation
let
    Source = Csv.Document(File.Contents(DataRoot & "models\\model_evaluation.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    PromotedHeaders
