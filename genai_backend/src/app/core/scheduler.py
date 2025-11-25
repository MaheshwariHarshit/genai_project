# FILE: src/app/core/scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from app.services.kpi_engine import compute_team_kpis
import logging

def refresh_all_kpis():
    logging.info('Scheduled: refresh_all_kpis running (stub)')

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(refresh_all_kpis, 'interval', hours=24)
    scheduler.start()
