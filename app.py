from flask import Flask, render_template, request, redirect, url_for, jsonify, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from sqlalchemy import func
from urllib.parse import quote

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///badminton_expenses.db'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'backup_key_for_dev')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ======================= DATABASE MODELS =======================

class Player(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.String(1), default='A', nullable=False)
    
    split_players = db.relationship('SplitPlayer', backref='player', lazy=True, cascade='all, delete-orphan')
    made_payments = db.relationship('Payment', foreign_keys='Payment.payer_id', back_populates='payer', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Player {self.name}>'


class Split(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.now)
    court_amount = db.Column(db.Float, nullable=False)
    total_hours = db.Column(db.Float, nullable=False)
    shuttlecock_amount = db.Column(db.Float, nullable=False)
    notes = db.Column(db.String(255))
    is_settled = db.Column(db.Boolean, default=False)
    
    split_players = db.relationship('SplitPlayer', backref='split', lazy=True, cascade='all, delete-orphan')
    hourly_attendance = db.relationship('HourlyAttendance', backref='split', lazy=True, cascade='all, delete-orphan')
    payments = db.relationship('Payment', backref='split', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Split {self.id}>'
    
    def get_total_expense(self):
        return self.court_amount + self.shuttlecock_amount
    
    def get_player_settlements(self):
        """Returns a dictionary of player settlements"""
        settlements = {}
        
        # Calculate court expenses for each player
        court_expenses = self._calculate_court_expenses()
        
        # Calculate shuttlecock expenses for each player
        total_players = len(self.split_players)
        shuttlecock_per_player = self.shuttlecock_amount / total_players if total_players > 0 else 0
        
        for sp in self.split_players:
            total_expense = court_expenses.get(sp.player_id, 0) + shuttlecock_per_player
            settlements[sp.player_id] = {
                'player_name': sp.player.name,
                'court_expense': court_expenses.get(sp.player_id, 0),
                'shuttlecock_expense': shuttlecock_per_player,
                'total_expense': total_expense
            }
        
        return settlements
    
    def _calculate_court_expenses(self):
        """Calculate court expenses based on hourly attendance"""
        court_expenses = {}
        
        for sp in self.split_players:
            court_expenses[sp.player_id] = 0
        
        # Get hourly attendance data
        hourly_data = sorted(HourlyAttendance.query.filter_by(split_id=self.id).all(), 
                           key=lambda x: x.hour)
        
        if not hourly_data:
            # Fallback: If no hourly data, split equally among all players
            court_per_player = self.court_amount / len(self.split_players) if self.split_players else 0
            for sp in self.split_players:
                court_expenses[sp.player_id] = court_per_player
        else:
            # Calculate based on hourly attendance
            for ha in hourly_data:
                if ha.num_players > 0:
                    cost_per_player = ha.court_cost / ha.num_players
                    # Add cost to each player in this hour
                    for player_id_str in ha.player_ids.split(','):
                        player_id = int(player_id_str.strip())
                        court_expenses[player_id] = court_expenses.get(player_id, 0) + cost_per_player
        
        return court_expenses


# ------------------- Jinja helpers & auth -------------------
@app.context_processor
def inject_current_year():
    # Use system local time year
    return {'current_year': datetime.now().year}


# Simple login: one admin user with password from env var ADMIN_PASSWORD
ADMIN_USER = 'admin'
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'test')


@app.before_request
def require_login():
    # Allow static, login, favicon and health endpoints without auth
    allowed_paths = ['/login', '/static', '/favicon.ico']
    if any(request.path.startswith(p) for p in allowed_paths):
        return
    if request.endpoint == 'login':
        return
    if not session.get('user'):
        return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USER and ADMIN_PASSWORD and password == ADMIN_PASSWORD:
            session['user'] = ADMIN_USER
            flash('Logged in successfully', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials', 'error')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out', 'success')
    return redirect(url_for('login'))


class SplitPlayer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    split_id = db.Column(db.Integer, db.ForeignKey('split.id'), nullable=False)
    player_id = db.Column(db.Integer, db.ForeignKey('player.id'), nullable=False)
    
    def __repr__(self):
        return f'<SplitPlayer {self.player_id} in {self.split_id}>'


class HourlyAttendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    split_id = db.Column(db.Integer, db.ForeignKey('split.id'), nullable=False)
    hour = db.Column(db.Integer, nullable=False)  # Hour number (1, 2, 3...)
    num_players = db.Column(db.Integer, nullable=False)
    court_cost = db.Column(db.Float, nullable=False)
    player_ids = db.Column(db.String(500), nullable=False)  # comma-separated player IDs
    
    def __repr__(self):
        return f'<HourlyAttendance hour={self.hour} players={self.num_players}>'


class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    split_id = db.Column(db.Integer, db.ForeignKey('split.id'), nullable=False)
    payer_id = db.Column(db.Integer, db.ForeignKey('player.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.now)
    notes = db.Column(db.String(255))
    
    payer = db.relationship('Player', foreign_keys=[payer_id], back_populates='made_payments')
    
    def __repr__(self):
        return f'<Payment {self.payer.name} paid {self.amount}>'


# ======================= ROUTES =======================

@app.route('/')
def home():
    """Display latest 10 splits as cards"""
    splits = Split.query.order_by(Split.date.desc()).limit(10).all()
    stats = {
        'total_splits': Split.query.count(),
        'total_players': Player.query.filter_by(status='A').count(),
        'total_amount': db.session.query(func.sum(Split.court_amount + Split.shuttlecock_amount)).scalar() or 0
    }
    return render_template('index.html', splits=splits, stats=stats)


@app.route('/split/new', methods=['GET', 'POST'])
def create_split():
    """Create a new split"""
    players = Player.query.filter_by(status='A').all()
    
    if request.method == 'POST':
        try:
            court_amount = float(request.form.get('court_amount'))
            total_hours = float(request.form.get('total_hours'))
            shuttlecock_amount = float(request.form.get('shuttlecock_amount'))
            notes = request.form.get('notes', '')
            selected_players = request.form.getlist('players')
            
            if not selected_players:
                flash('Please select at least one player', 'error')
                return redirect(url_for('create_split'))

            # Validate selected players are active
            for pid in selected_players:
                p = Player.query.get(int(pid))
                if not p or p.status != 'A':
                    flash('One or more selected players are not active', 'error')
                    return redirect(url_for('create_split'))
            
            # Create new split
            split = Split(
                court_amount=court_amount,
                total_hours=total_hours,
                shuttlecock_amount=shuttlecock_amount,
                notes=notes
            )
            db.session.add(split)
            db.session.flush()  # Get the ID without committing
            
            # Add players to split
            for player_id in selected_players:
                sp = SplitPlayer(split_id=split.id, player_id=int(player_id))
                db.session.add(sp)
            
            # Store hourly attendance info in session for next step
            db.session.commit()
            flash('Split created. Now add hourly attendance details.', 'success')
            return redirect(url_for('edit_split_hours', split_id=split.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating split: {str(e)}', 'error')
    
    return render_template('create_split.html', players=players)


@app.route('/split/<int:split_id>/hours', methods=['GET', 'POST'])
def edit_split_hours(split_id):
    """Edit hourly attendance for a split"""
    split = Split.query.get_or_404(split_id)
    
    if request.method == 'POST':
        try:
            # Clear existing hourly attendance
            HourlyAttendance.query.filter_by(split_id=split_id).delete()
            
            # Calculate number of half-hour slots
            num_slots = int(split.total_hours * 2)
            
            # Get half-hourly data from form
            for i in range(1, num_slots + 1):
                player_ids = request.form.getlist(f'hour_{i}_players')
                
                if player_ids:
                    # Each slot is 0.5 hours, so divide court cost accordingly
                    court_cost = float(split.court_amount) / (split.total_hours * 2)
                    ha = HourlyAttendance(
                        split_id=split_id,
                        hour=i,
                        num_players=len(player_ids),
                        court_cost=court_cost,
                        player_ids=','.join(player_ids)
                    )
                    db.session.add(ha)
            
            db.session.commit()
            flash('Hourly attendance updated successfully!', 'success')
            return redirect(url_for('view_split', split_id=split_id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating hourly attendance: {str(e)}', 'error')
    
    split_players = split.split_players
    # Generate list of half-hour slots (1, 1.5, 2, 2.5, etc.)
    num_slots = int(split.total_hours * 2)
    hours = [round(i * 0.5, 1) for i in range(1, num_slots + 1)]
    
    return render_template('edit_split_hours.html', split=split, split_players=split_players, hours=hours, num_slots=num_slots)


@app.route('/split/<int:split_id>')
def view_split(split_id):
    """View split details and settlements"""
    split = Split.query.get_or_404(split_id)
    settlements = split.get_player_settlements()
    
    # Get payments for this split
    payments = Payment.query.filter_by(split_id=split_id).all()
    
    # Calculate who owes what
    owes_dict = {}
    for settlement in settlements.values():
        owes_dict[settlement['player_name']] = settlement['total_expense']
    
    paid_dict = {}
    for payment in payments:
        paid_dict[payment.payer.name] = paid_dict.get(payment.payer.name, 0) + payment.amount
    
    # Calculate balances
    balances = {}
    for player_name in owes_dict.keys():
        owes = owes_dict.get(player_name, 0)
        paid = paid_dict.get(player_name, 0)
        balances[player_name] = owes - paid
    
    return render_template('view_split.html', split=split, settlements=settlements, 
                         payments=payments, balances=balances, owes_dict=owes_dict, paid_dict=paid_dict)


@app.route('/split/<int:split_id>/delete', methods=['POST'])
def delete_split(split_id):
    """Delete a split and all associated data"""
    split = Split.query.get_or_404(split_id)
    try:
        split_date = split.date.strftime('%d %B %Y')
        # Delete the split - cascading deletes will handle related records
        db.session.delete(split)
        db.session.commit()
        flash(f'Split from {split_date} deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting split: {str(e)}', 'error')
    
    return redirect(url_for('home'))


@app.route('/player/new', methods=['GET', 'POST'])
def add_player():
    """Add a new player"""
    if request.method == 'POST':
        try:
            name = request.form.get('name').strip()
            
            if not name:
                flash('Player name is required', 'error')
                return redirect(url_for('add_player'))
            
            # Check if player already exists
            existing = Player.query.filter_by(name=name).first()
            if existing:
                if existing.status == 'D':
                    existing.status = 'A'
                    db.session.commit()
                    flash(f'Player "{name}" reactivated', 'success')
                    return redirect(url_for('home'))
                else:
                    flash(f'Player "{name}" already exists', 'error')
                    return redirect(url_for('add_player'))
            
            player = Player(name=name, status='A')
            db.session.add(player)
            db.session.commit()
            flash(f'Player "{name}" added successfully!', 'success')
            return redirect(url_for('home'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding player: {str(e)}', 'error')
    
    return render_template('add_player.html')


@app.route('/players')
def players_list():
    """List all players"""
    players = Player.query.filter_by(status='A').all()
    return render_template('players_list.html', players=players)


@app.route('/player/<int:player_id>/delete', methods=['POST'])
def delete_player(player_id):
    """Delete a player and associated records"""
    player = Player.query.get_or_404(player_id)
    try:
        name = player.name
        # Soft delete: mark status as 'D'
        player.status = 'D'
        db.session.commit()
        flash(f'Player "{name}" marked deleted', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting player: {str(e)}', 'error')
    return redirect(url_for('players_list'))


@app.route('/player/<int:player_id>')
def player_stats(player_id):
    """View player statistics and expense history"""
    player = Player.query.get_or_404(player_id)
    
    # Get all splits player participated in
    player_splits = db.session.query(Split).join(SplitPlayer).filter(
        SplitPlayer.player_id == player_id
    ).order_by(Split.date.desc()).all()
    
    # Calculate total expenses and payments
    total_owed = 0
    total_paid = 0
    
    for split in player_splits:
        settlements = split.get_player_settlements()
        if player_id in settlements:
            total_owed += settlements[player_id]['total_expense']
    
    total_paid = db.session.query(func.sum(Payment.amount)).filter(
        Payment.payer_id == player_id
    ).scalar() or 0
    
    balance = total_owed - total_paid
    
    return render_template('player_stats.html', player=player, player_splits=player_splits, 
                         total_owed=total_owed, total_paid=total_paid, balance=balance)


@app.route('/payment/<int:split_id>/add', methods=['GET', 'POST'])
def add_payment(split_id):
    """Add a payment for a split"""
    split = Split.query.get_or_404(split_id)
    players = [sp.player for sp in split.split_players]
    
    if request.method == 'POST':
        try:
            payer_id = int(request.form.get('payer_id'))
            amount = float(request.form.get('amount'))
            notes = request.form.get('notes', '')
            
            payment = Payment(split_id=split_id, payer_id=payer_id, amount=amount, notes=notes)
            db.session.add(payment)
            db.session.commit()
            
            flash(f'Payment recorded successfully!', 'success')
            return redirect(url_for('view_split', split_id=split_id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error recording payment: {str(e)}', 'error')
    
    return render_template('add_payment.html', split=split, players=players)


@app.route('/split/<int:split_id>/whatsapp')
def whatsapp_share(split_id):
    """Generate WhatsApp message with expense details"""
    split = Split.query.get_or_404(split_id)
    settlements = split.get_player_settlements()
    payments = Payment.query.filter_by(split_id=split_id).all()
    
    # Calculate hours per player
    hours_per_player = {}
    hourly_attendance = HourlyAttendance.query.filter_by(split_id=split_id).all()
    for ha in hourly_attendance:
        for player_id_str in ha.player_ids.split(','):
            player_id = int(player_id_str.strip())
            # Each attendance record is a 30-minute slot, so add 0.5 hours
            hours_per_player[player_id] = hours_per_player.get(player_id, 0) + 0.5
    
    # Build message
    message = f"*Badminton Expense Split*\n"
    message += f"Date: {split.date.strftime('%Y-%m-%d %H:%M')}\n"
    message += f"Court: ₹{split.court_amount} | Shuttlecock: ₹{split.shuttlecock_amount}\n"
    
    # Calculate shuttlecock share per head
    total_players = len(split.split_players)
    shuttlecock_per_head = split.shuttlecock_amount / total_players if total_players > 0 else 0
    message += f"Shuttlecock Share Per Head: ₹{shuttlecock_per_head:.2f}\n\n"
    
    message += "*Total Expenses Per Player(Court & Shuttlecock):*\n"
    for player_id, settlement in settlements.items():
        hours = hours_per_player.get(player_id, 0)
        message += f"• {settlement['player_name']} ({hours:.1f} hrs): ₹{settlement['total_expense']:.2f}\n"
    
    if payments:
        message += f"\n*Payments Received:*\n"
        for payment in payments:
            message += f"• {payment.payer.name}: ₹{payment.amount:.2f}\n"
    
    # URL encode the message
    encoded_message = quote(message)
    whatsapp_url = f"https://wa.me/?text={encoded_message}"
    
    return redirect(whatsapp_url)


@app.route('/api/settlement-summary')
def settlement_summary():
    """API endpoint for settlement summary across all splits"""
    # Get all unsettled splits
    splits = Split.query.filter_by(is_settled=False).all()
    
    total_summary = {}
    
    for split in splits:
        settlements = split.get_player_settlements()
        for player_id, settlement in settlements.items():
            if settlement['player_name'] not in total_summary:
                total_summary[settlement['player_name']] = {'owed': 0, 'paid': 0}
            total_summary[settlement['player_name']]['owed'] += settlement['total_expense']
    
    # Add payments
    payments = Payment.query.all()
    for payment in payments:
        payer_name = payment.payer.name if payment.payer else 'Unknown'
        if payer_name not in total_summary:
            total_summary[payer_name] = {'owed': 0, 'paid': 0}
        total_summary[payer_name]['paid'] += payment.amount
    
    # Calculate balances
    for player_name in total_summary:
        total_summary[player_name]['balance'] = total_summary[player_name]['owed'] - total_summary[player_name]['paid']
    
    return jsonify(total_summary)


@app.route('/history')
def history():
    """View all expense history"""
    splits = Split.query.order_by(Split.date.desc()).all()
    return render_template('history.html', splits=splits)


# ======================= ERROR HANDLERS =======================

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error='Page not found'), 404


@app.errorhandler(500)
def server_error(error):
    return render_template('error.html', error='Server error'), 500


# ======================= DATABASE INITIALIZATION =======================

@app.before_request
def create_tables():
    """Create database tables if they don't exist"""
    db.create_all()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run()
