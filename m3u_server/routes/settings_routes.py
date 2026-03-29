from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from .. import db, scheduler
from ..models import Setting
from ..forms import SettingsForm
from ..scheduler_jobs import disable_channels_without_epg

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('/', methods=['GET', 'POST'])
def manage_settings():
    form = SettingsForm()

    # Get or create setting
    disable_epg_setting = Setting.query.filter_by(key='DISABLE_CHANNELS_WITHOUT_EPG').first()
    if not disable_epg_setting:
        disable_epg_setting = Setting(key='DISABLE_CHANNELS_WITHOUT_EPG', value='True')
        db.session.add(disable_epg_setting)
        db.session.commit()

    if form.validate_on_submit():
        disable_epg_setting.value = 'True' if form.disable_channels_without_epg.data else 'False'
        db.session.commit()

        # Trigger background job to immediately apply rules based on new setting
        scheduler.add_job(
            func=disable_channels_without_epg,
            id='manual_sync_channel_states',
            name='Manual Sync Channel States',
            replace_existing=True,
            misfire_grace_time=None,
            trigger='date' # Run immediately
        )

        flash('Settings saved successfully. Background job started to synchronize channel states.', 'success')
        return redirect(url_for('settings.manage_settings'))
    elif request.method == 'GET':
        form.disable_channels_without_epg.data = disable_epg_setting.value.lower() == 'true'

    return render_template('manage_settings.html', form=form, title="Settings")
