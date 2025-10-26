# FinanceFlow - Personal Finance Tracker

## Video Demo
**https://youtu.be/PBsjhjBQz3c**

## Overview
FinanceFlow is a personal finance management app I built to help people track their money across multiple accounts, set budgets, and work towards savings goals. It uses Django for the backend API and React for a responsive frontend interface.

## Distinctiveness and Complexity

This project is different from the previous course projects in several important ways. It's not a social network like Project 4 - there's no following users, no posts, no likes, nothing social at all. It's also not an e-commerce site like Project 2 - there are no products to buy or sell, no shopping cart, and no transactions between users. Instead, it's focused entirely on personal financial data management.

The complexity comes from building out a complete financial tracking system with real accounting logic. Every transaction affects account balances automatically. Budgets aggregate spending from transactions. Goals track progress as you contribute money. Everything updates in real-time without page refreshes.

I had to implement proper double-entry bookkeeping where transactions correctly increase or decrease account balances depending on type. Transfers move money between accounts. The Transaction model has custom save() and delete() methods that handle all this balance updating automatically. If you edit or delete a transaction, the system reverses the old balance change and applies the new one.

The Budget model does real-time spending calculations by aggregating transactions within specific date ranges. It calculates how much you've spent, what percentage of your budget is used, and whether you're approaching your limit. The Goal model tracks savings progress and lets you contribute money from your accounts, which creates an expense transaction and updates both the goal and account balance.

On the frontend, I built a single-page application in React with 11 main components. The dashboard shows your total balance, income, expenses, recent transactions, and spending breakdown by category. Everything loads via AJAX calls to the Django REST API. I added filtering for transactions (by type, account, and date), progress bars for budgets and goals, and modal forms that keep you on the same page instead of navigating around.

The app handles three transaction types (income, expense, transfer) with different UI flows. For transfers, you select both a source and destination account. For budgets, you can set weekly, monthly, or yearly periods and get color-coded warnings when you're approaching your limit. The goals component shows progress bars and lets you make contributions that automatically deduct from a selected account.

I also built in proper authentication where all data is filtered by the logged-in user. The registration process automatically creates 12 default categories (like Salary, Food & Dining, Transportation) so new users can start tracking immediately. The mobile-responsive design adjusts from 1 column on phones to 4 columns on large screens.

## Files and Structure

**Backend (Django):**
- `finance/models.py` - Contains 5 models: Account (stores bank accounts with balances), Category (organizes transactions), Transaction (records money movements with custom save/delete methods), Budget (tracks spending limits), and Goal (manages savings objectives). The Transaction model is the most complex with logic to update account balances automatically.
- `finance/serializers.py` - DRF serializers that convert model instances to JSON. Includes computed fields like spent_amount for budgets and percentage_complete for goals.
- `finance/views.py` - API ViewSets providing CRUD operations for all models. Has custom actions for transaction summaries and goal contributions. Filters all queries by the logged-in user.
- `finance/urls.py` - URL routing for the API endpoints using DRF's router.
- `finance/admin.py` - Admin interface configuration for managing models.
- `capstone/settings.py` - Django settings including REST framework configuration, CORS settings, and installed apps.
- `capstone/urls.py` - Main URL configuration including authentication endpoints.

**Frontend (React):**
- `finance/templates/finance/index.html` - Single HTML template that loads the React app containing all components:
  - `App` - Root component handling routing and authentication state
  - `Login` - User login form with validation
  - `Register` - Registration form with password confirmation
  - `Dashboard` - Summary view showing statistics, recent transactions, and spending breakdown
  - `Accounts` - Manage bank accounts with create/edit/delete functionality
  - `Transactions` - View and filter transactions with advanced filtering options
  - `Budgets` - Set and monitor spending limits with visual progress indicators
  - `Goals` - Track savings goals and make contributions
  - `Categories` - Manage custom income and expense categories
  - `Navbar` - Navigation component
  - `Settings` - User profile management

**Configuration:**
- `requirements.txt` - Python dependencies (Django, DRF, django-cors-headers)
- `db.sqlite3` - SQLite database file (created after migrations)

## Running the Application

1. Make sure you have Python 3.8 or later installed.

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run migrations to set up the database:
```bash
python manage.py makemigrations finance
python manage.py migrate
```

4. Start the server:
```bash
python manage.py runserver
```

5. Open your browser and go to http://127.0.0.1:8000/

6. Register a new account to get started. The system will automatically create default categories for you.

## Additional Notes

The app uses Django's session-based authentication, so users stay logged in across browser sessions. All monetary amounts use DecimalField for precision. Account balances are calculated fields based on transactions - they're never edited directly.

I used Django REST Framework for the API to get clean CRUD operations and easy serialization. The frontend makes AJAX calls using Axios and handles CSRF tokens for Django. The UI is built with Tailwind CSS for responsive design without writing much custom CSS.

One thing to note: if you delete an account, all its transactions get deleted too (CASCADE). Same with categories and budgets. This is intentional to keep data consistent.

The dashboard calculations happen in real-time by aggregating the current month's transactions. Budget spent amounts aggregate transactions within the budget's date range. Everything updates immediately when you add, edit, or delete transactions.

For a production deployment, you'd want to switch from SQLite to PostgreSQL, add environment variables for secrets, enable Django's security settings, and serve static files properly. But for development, SQLite works fine.