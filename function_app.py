import logging
import azure.functions as func

from main import run_job  # reuse your existing logic

app = func.FunctionApp()

@app.timer_trigger(
    schedule="0 0 2 * * *",   # daily at 02:00 UTC
    arg_name="myTimer",
    run_on_startup=False,
    use_monitor=True
)
def daily_sync(myTimer: func.TimerRequest) -> None:
    if myTimer.past_due:
        logging.warning("Timer trigger is past due")

    logging.info("Starting daily SharePoint → Postgres sync")

    # Run organizations first (lookup source)
    run_job("organizations")

    # Then buildings (depends on organizations)
    run_job("buildings")

    logging.info("Daily SharePoint → Postgres sync completed")
