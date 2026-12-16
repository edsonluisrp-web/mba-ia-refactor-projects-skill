from flask import g, jsonify

from utils.time import utcnow


class ReportController:
    def __init__(self, report_service, settings):
        self.reports = report_service
        self.settings = settings

    def summary(self):
        return jsonify(self.reports.summary()), 200

    def user_report(self, user_id):
        return jsonify(self.reports.user_report(user_id, actor=g.current_user)), 200

    def health(self):
        return {'status': 'ok', 'timestamp': str(utcnow())}

    def index(self):
        return {'message': 'Task Manager API', 'version': self.settings.APP_VERSION}
