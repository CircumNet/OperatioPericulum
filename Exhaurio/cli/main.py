import json
import typer
from backend.app.chains import get_balance
app=typer.Typer(help="MultiChain platform Linux CLI")
lab=typer.Typer(help="Safe local security research simulator")
app.add_typer(lab,name="lab")
@app.command()
def health(): typer.echo("MultiChain CLI ready. API health endpoint: GET /health")
@app.command()
def networks():
    data=[{"id":"tron","asset":"TRX"},{"id":"solana","asset":"SOL"},{"id":"bsc","asset":"BNB"},
          {"id":"ethereum","asset":"ETH"},{"id":"polygon","asset":"POL"},{"id":"base","asset":"ETH"}]
    typer.echo(json.dumps(data,indent=2))
@app.command()
def balance(network:str=typer.Option(...),address:str=typer.Option(...)):
    # Read-only public balance query; no private key or signature required.
    try: typer.echo(json.dumps(get_balance(network,address),indent=2))
    except Exception as exc: typer.echo(str(exc),err=True); raise typer.Exit(code=1)
@lab.command("simulate-rejection")
def simulate_rejection(attempts:int=typer.Option(3,min=1,max=10)):
    events=[{"attempt":n,"result":"user_rejected","broadcast":False} for n in range(1,attempts+1)]
    typer.echo(json.dumps({"mode":"simulation_only","events":events,
        "finding":"Repeated prompts indicate coercive UX."},indent=2))
if __name__=="__main__": app()
