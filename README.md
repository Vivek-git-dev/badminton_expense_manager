# 🏸 Badminton Expense Splitter

A Flask web application to manage and split badminton expenses among friends with ease.

## Features

✨ **Core Features:**
- 📊 **Expense Splitting**: Intelligently split court costs based on hourly attendance
- 🎯 **Multi-hour Sessions**: Handle sessions where players join/leave at different hours
- 👥 **Player Management**: Save player profiles for reuse
- 💰 **Expense Tracking**: Track court booking, shuttlecock costs, and payments
- 📱 **WhatsApp Integration**: Share expense details directly on WhatsApp
- 📈 **Statistics & History**: View player statistics and complete expense history
- 💳 **Payment Tracking**: Record and track who paid and who owes

## How It Works

### Court Cost Splitting (Example)
```
Hour 1: 5 players = ₹200 court cost
  - Each player pays: ₹200/5 = ₹40

Hour 2: 6 players (1 new person) = ₹200 court cost
  - Each player pays: ₹200/6 ≈ ₹33.33
  - Original 5 pay for 2 hours
  - New player pays for 1 hour
```

### Shuttlecock Cost Splitting
```
All players split equally regardless of hours played
Total shuttlecock: ₹600
6 players
Each pays: ₹600/6 = ₹100
```

## Installation

### 1. Clone/Download the Project
```bash
cd Badminton_split_new
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

The app will be available at `http://localhost:5000`

## Usage Guide

### 1. Add Players
- Navigate to "Players" → "Add Player"
- Enter player names
- Save for future use

### 2. Create a Split
- Click "Create New Split"
- Enter court amount and total hours
- Enter shuttlecock expense
- Select all players who participated
- Submit

### 3. Set Hourly Attendance
- For each hour, select which players were present
- The app automatically calculates fair splits based on attendance
- View and confirm the details

### 4. Record Payments
- Click "View Details" on any split
- Click "Record Payment"
- Select who paid and the amount
- Add optional notes (UPI, Cash, etc.)

### 5. Share via WhatsApp
- Click "Share on WhatsApp" on any split
- A WhatsApp message with all expense details will be prepared
- Send to your group chat

### 6. Track & Analyze
- View player statistics
- See expense history
- Check payment balances
- Identify who owes what

## Database Schema

### Players Table
- `id`: Primary Key
- `name`: Player Name
- `created_at`: Creation Timestamp

### Splits Table
- `id`: Primary Key
- `date`: Split Date
- `court_amount`: Court Booking Cost
- `total_hours`: Total Hours Played
- `shuttlecock_amount`: Shuttlecock Cost
- `notes`: Optional Notes
- `is_settled`: Settlement Status

### SplitPlayer Table
- `id`: Primary Key
- `split_id`: Foreign Key to Splits
- `player_id`: Foreign Key to Players

### HourlyAttendance Table
- `id`: Primary Key
- `split_id`: Foreign Key to Splits
- `hour`: Hour Number
- `num_players`: Number of Players in this Hour
- `court_cost`: Court Cost for this Hour
- `player_ids`: Comma-separated Player IDs

### Payments Table
- `id`: Primary Key
- `split_id`: Foreign Key to Splits
- `payer_id`: Foreign Key to Players
- `amount`: Payment Amount
- `date`: Payment Date
- `notes`: Optional Notes

## API Endpoints

### Home
- `GET /` - Dashboard with latest 10 splits

### Splits
- `GET /split/new` - Create split form
- `POST /split/new` - Create split
- `GET /split/<id>` - View split details
- `GET /split/<id>/hours` - Edit hourly attendance
- `POST /split/<id>/hours` - Save hourly attendance
- `GET /split/<id>/whatsapp` - Share on WhatsApp

### Players
- `GET /players` - List all players
- `GET /player/new` - Add player form
- `POST /player/new` - Add player
- `GET /player/<id>` - Player statistics

### Payments
- `GET /payment/<split_id>/add` - Add payment form
- `POST /payment/<split_id>/add` - Record payment

### History
- `GET /history` - Complete expense history

### API
- `GET /api/settlement-summary` - Settlement summary (JSON)

## Technology Stack

- **Backend**: Flask (Python Web Framework)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: Bootstrap 5 + Jinja2 Templates
- **Styling**: Custom CSS with Gradient Backgrounds
- **Icons**: Bootstrap Icons

## Project Structure

```
Badminton_split_new/
├── app.py                      # Main Flask Application
├── requirements.txt            # Python Dependencies
├── badminton_expenses.db       # SQLite Database (auto-created)
├── templates/
│   ├── base.html              # Base Template
│   ├── index.html             # Home/Dashboard
│   ├── create_split.html      # Create Split Form
│   ├── edit_split_hours.html  # Hourly Attendance Form
│   ├── view_split.html        # Split Details
│   ├── add_player.html        # Add Player Form
│   ├── players_list.html      # Player List
│   ├── player_stats.html      # Player Statistics
│   ├── add_payment.html       # Payment Form
│   ├── history.html           # Expense History
│   └── error.html             # Error Page
└── static/                    # Static Files (CSS, JS, Images)
```

## Tips & Tricks

### Bulk Player Addition
- Add all your regular badminton buddies upfront
- They'll be available for all future splits

### Hourly Attendance
- Be accurate with hourly attendance for fair splitting
- New players joining later pay less for court

### WhatsApp Sharing
- Share expense details instantly with your group
- Everyone gets clarity on who owes what

### Settlement
- Once all payments are made, mark as settled
- Useful for tracking resolved vs pending expenses

## Future Enhancements

- Email notifications
- Monthly settlement reports
- Expense categories
- Photo uploads
- Mobile app
- Automated settlement suggestions

## License

Open Source - Use freely!

## Support

For issues or suggestions, contact the admin.

---

Happy Badminton! 🏸
