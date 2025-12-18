import dash
from dash import Dash

app = Dash(
    __name__,
    title="Dashboard C.E.P",
    suppress_callback_exceptions=True,
    external_stylesheets=[
        'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap',
        'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css',
        '/assets/style.css'
    ]
)

server = app.server
app.config.suppress_callback_exceptions = True