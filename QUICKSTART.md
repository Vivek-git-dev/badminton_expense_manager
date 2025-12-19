# 🚀 Quick Start Guide

## Step 1: Install Dependencies
Open PowerShell in the project folder and run:
```powershell
pip install -r requirements.txt
```

## Step 2: Run the App
```powershell
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

## Step 3: Open in Browser
Navigate to: **http://localhost:5000**

## Step 4: Get Started

### First Time Setup:
1. **Add Players**: Go to Players → Add Player
   - Add all your badminton friends' names

2. **Create a Split**: Click "Create New Split"
   - Enter court amount (e.g., ₹1000)
   - Enter hours played (e.g., 2)
   - Enter shuttlecock cost (e.g., ₹500)
   - Select all players

3. **Set Hourly Attendance**: For each hour, select who played
   - Hour 1: All 5 players
   - Hour 2: 6 players (if someone joined)

4. **View Details**: See the settlement breakdown
   - Each player's court share
   - Each player's shuttlecock share
   - Total amount owed

5. **Record Payments**: Click "Record Payment"
   - Select who paid
   - Enter amount
   - Add notes if needed

6. **Share**: Click "Share on WhatsApp"
   - Opens WhatsApp with expense summary

## Database
The app uses SQLite - database file is created automatically:
- **File**: `badminton_expenses.db`
- **Location**: Same folder as `app.py`
- **No setup needed!**

## Troubleshooting

### Port Already in Use?
If port 5000 is in use, modify app.py:
```python
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Change to 5001
```

### Database Issues?
Delete `badminton_expenses.db` and restart - it'll recreate automatically.

### Import Errors?
Make sure you've activated the virtual environment:
```powershell
venv\Scripts\activate
```

## Keyboard Shortcuts
- `Ctrl+C` in terminal to stop the app
- `F5` in browser to refresh

## Need Help?
- Check the README.md for detailed documentation
- Review the app.py file for implementation details
- All templates are in the templates/ folder with inline comments

---

**You're all set! Happy badminton! 🏸**
