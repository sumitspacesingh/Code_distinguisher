
import dash
from dash import dcc, html, Input, Output, State
import difflib
import base64
import ast

app = dash.Dash(__name__)

def parse_contents(contents):
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    return decoded.decode('utf-8')

def analyze_ast(code):
    try:
        tree = ast.parse(code)
        funcs = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        return funcs, classes
    except:
        return [], []

app.layout = html.Div([
    html.H2("Content-Based Code Comparator"),

    html.Div([
        dcc.Upload(id='upload1', children=html.Button('Upload File 1')),
        dcc.Upload(id='upload2', children=html.Button('Upload File 2')),
    ]),

    html.Div([
        dcc.Textarea(id='code1', placeholder='Code 1', style={'width': '45%', 'height': 300}),
        dcc.Textarea(id='code2', placeholder='Code 2', style={'width': '45%', 'height': 300}),
    ], style={'display': 'flex', 'justify-content': 'space-between'}),

    html.Button("Compare", id='compare-btn', n_clicks=0),

    html.H3("Summary"),
    html.Div(id='summary'),

    html.H3("AST Differences"),
    html.Div(id='ast-output'),

    html.H3("Side-by-Side (Reference Only)"),
    html.Iframe(id='side-by-side', style={'width': '100%', 'height': '400px'}),

    html.H3("Content-Based Differences"),
    html.Div(id='diff-output')
])

@app.callback(Output('code1', 'value'), Input('upload1', 'contents'))
def load_file1(contents):
    if contents:
        return parse_contents(contents)
    return ""

@app.callback(Output('code2', 'value'), Input('upload2', 'contents'))
def load_file2(contents):
    if contents:
        return parse_contents(contents)
    return ""

@app.callback(
    [Output('diff-output', 'children'),
     Output('side-by-side', 'srcDoc'),
     Output('summary', 'children'),
     Output('ast-output', 'children')],
    Input('compare-btn', 'n_clicks'),
    State('code1', 'value'),
    State('code2', 'value')
)
def compare(n, code1, code2):
    if not code1 or not code2:
        return "Provide both codes", "", "", ""

    # Content-based comparison
    c1 = set(code1.splitlines())
    c2 = set(code2.splitlines())

    added = c2 - c1
    removed = c1 - c2
    common = c1 & c2

    styled_diff = []

    for line in sorted(added):
        styled_diff.append(html.Div("+ " + line, style={'color': 'green'}))

    for line in sorted(removed):
        styled_diff.append(html.Div("- " + line, style={'color': 'red'}))

    for line in sorted(common):
        styled_diff.append(html.Div("  " + line, style={'color': 'gray'}))

    summary = f"Added: {len(added)}, Removed: {len(removed)}, Common: {len(common)}"

    # Side-by-side reference diff
    html_diff = difflib.HtmlDiff().make_table(
        code1.splitlines(),
        code2.splitlines()
    )

    # AST analysis
    f1, c1_classes = analyze_ast(code1)
    f2, c2_classes = analyze_ast(code2)

    ast_text = html.Div([
        html.Div(f"Functions in Code1: {f1}"),
        html.Div(f"Functions in Code2: {f2}"),
        html.Div(f"Classes in Code1: {c1_classes}"),
        html.Div(f"Classes in Code2: {c2_classes}")
    ])

    return styled_diff, html_diff, summary, ast_text

if __name__ == '__main__':
    app.run(debug=True)
