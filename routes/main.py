from flask import Blueprint, render_template
from flask_login import login_required, current_user

main_bp = Blueprint('main', __name__)

@main_bp.route('/admin')
@login_required
def admin_dashboard():
    """Tableau de bord admin"""
    if current_user.role != 'admin':
        return "Accès non autorisé", 403
    return render_template('admin/dashboard.html')
