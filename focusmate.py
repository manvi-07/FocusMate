import tkinter as tk
from tkinter import ttk, messagebox, font
import time
import sqlite3
import datetime
import threading
import json
import os
from pathlib import Path

class ProductivityTracker:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_database()
        self.setup_variables()
        self.setup_ui()
        self.load_user_data()
        
    def setup_database(self):
        """Initialize SQLite database with enhanced tables"""
        self.conn = sqlite3.connect('enhanced_tracker.db')
        self.c = self.conn.cursor()
        
        # Enhanced activity log table
        self.c.execute('''CREATE TABLE IF NOT EXISTS activities 
                         (id INTEGER PRIMARY KEY, 
                          name TEXT, 
                          start_time TEXT, 
                          end_time TEXT, 
                          duration INTEGER,
                          xp_earned INTEGER,
                          category TEXT,
                          date TEXT)''')
        
        # User progress table
        self.c.execute('''CREATE TABLE IF NOT EXISTS user_progress 
                         (id INTEGER PRIMARY KEY,
                          level INTEGER DEFAULT 1,
                          total_xp INTEGER DEFAULT 0,
                          total_hours REAL DEFAULT 0,
                          streak_days INTEGER DEFAULT 0,
                          achievements TEXT DEFAULT '[]')''')
        
        # Sleep tracking table
        self.c.execute('''CREATE TABLE IF NOT EXISTS sleep_log 
                         (id INTEGER PRIMARY KEY,
                          sleep_time TEXT,
                          wake_time TEXT,
                          duration REAL,
                          quality INTEGER DEFAULT 7,
                          date TEXT)''')
        
        self.conn.commit()
        
    def setup_variables(self):
        """Initialize tracking variables"""
        self.current_page = tk.StringVar(value="dashboard")
        self.is_tracking = False
        self.start_time = None
        self.session_time = 0
        self.current_activity = tk.StringVar()
        self.timer_thread = None
        
        # User data
        self.user_level = tk.IntVar(value=1)
        self.user_xp = tk.IntVar(value=0)
        self.user_streak = tk.IntVar(value=0)
        self.total_hours = tk.DoubleVar(value=0.0)
        
    def load_user_data(self):
            self.user_data = {}
            print("user data loaded...")

        
    def setup_ui(self):
        """Setup the main UI"""
        self.root.title("ProTracker - Advanced Productivity System")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f2f5')
        
        # Custom fonts
        self.title_font = font.Font(family="Arial", size=16, weight="bold")
        self.header_font = font.Font(family="Arial", size=14, weight="bold")
        self.normal_font = font.Font(family="Arial", size=10)
        
        # Create main container
        self.main_container = tk.Frame(self.root, bg='#f0f2f5')
        self.main_container.pack(fill='both', expand=True)
        
        # Create navigation
        self.create_navigation()
        
        # Create content area
        self.content_frame = tk.Frame(self.main_container, bg='#f0f2f5')
        self.content_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        # Show dashboard by default
        self.show_page("dashboard")
        
    def create_navigation(self):
        """Create left navigation panel"""
        nav_frame = tk.Frame(self.main_container, bg='#2c3e50', width=200)
        nav_frame.pack(side='left', fill='y')
        nav_frame.pack_propagate(False)
        
        # App title
        title_label = tk.Label(nav_frame, text="ProTracker", 
                              font=self.title_font, fg='white', bg='#2c3e50')
        title_label.pack(pady=20)
        
        # User level display
        level_frame = tk.Frame(nav_frame, bg='#34495e', relief='raised', bd=2)
        level_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(level_frame, text=f"Level {self.user_level.get()}", 
                font=self.header_font, fg='#f39c12', bg='#34495e').pack(pady=5)
                
        # XP Progress bar
        self.xp_progress = ttk.Progressbar(level_frame, length=150, mode='determinate')
        self.xp_progress.pack(pady=5)
        
        tk.Label(level_frame, text=f"XP: {self.user_xp.get()}", 
                font=self.normal_font, fg='white', bg='#34495e').pack(pady=2)
        
        # Navigation buttons
        nav_buttons = [
            ("🏠 Dashboard", "dashboard"),
            ("⏱️ Tracker", "tracker"), 
            ("📊 Analytics", "analytics"),
            ("🌙 Sleep", "sleep"),
            ("🏆 Achievements", "achievements"),
            ("👤 Profile", "profile")
        ]
        
        for text, page in nav_buttons:
            btn = tk.Button(nav_frame, text=text, font=self.normal_font,
                           command=lambda p=page: self.show_page(p),
                           bg='#34495e', fg='white', bd=0, pady=10,
                           activebackground='#3498db', activeforeground='white',
                           cursor='hand2', width=18, anchor='w')
            btn.pack(fill='x', padx=5, pady=2)
            
    def show_page(self, page_name):
        """Switch between different pages"""
        # Clear current content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
        # Show selected page
        if page_name == "dashboard":
            self.create_dashboard()
        elif page_name == "tracker":
            self.create_tracker()
        elif page_name == "analytics":
            self.create_analytics()
        elif page_name == "sleep":
            self.create_sleep_page()
        elif page_name == "achievements":
            self.create_achievements()
        elif page_name == "profile":
            self.create_profile()
            
    def create_dashboard(self):
        """Create dashboard page"""
        # Header
        header = tk.Label(self.content_frame, text="Dashboard Overview", 
                         font=self.title_font, bg='#f0f2f5', fg='#2c3e50')
        header.pack(pady=10)
        
        # Stats cards container
        stats_container = tk.Frame(self.content_frame, bg='#f0f2f5')
        stats_container.pack(fill='x', pady=10)
        
        # Create stat cards
        stats = [
            ("Total Hours", f"{self.total_hours.get():.1f}h", "#3498db"),
            ("Current Level", f"Level {self.user_level.get()}", "#e74c3c"),
            ("Streak Days", f"{self.user_streak.get()} days", "#27ae60"),
            ("Total XP", f"{self.user_xp.get()} XP", "#f39c12")
        ]
        
        for i, (title, value, color) in enumerate(stats):
            card = tk.Frame(stats_container, bg='white', relief='raised', bd=2)
            card.grid(row=0, column=i, padx=10, pady=5, sticky='ew')
            stats_container.columnconfigure(i, weight=1)
            
            tk.Label(card, text=title, font=self.normal_font, 
                    bg='white', fg='#7f8c8d').pack(pady=5)
            tk.Label(card, text=value, font=self.header_font, 
                    bg='white', fg=color).pack(pady=5)
        
        # Recent activities
        self.create_recent_activities()
        
        # Quick actions
        self.create_quick_actions()
        
    def create_recent_activities(self):
        """Show recent activities on dashboard"""
        activities_frame = tk.LabelFrame(self.content_frame, text="Recent Activities", 
                                       font=self.header_font, bg='white', fg='#2c3e50')
        activities_frame.pack(fill='both', expand=True, pady=10)
        
        # Get recent activities from database
        self.c.execute("SELECT name, duration, xp_earned, date FROM activities ORDER BY id DESC LIMIT 5")
        activities = self.c.fetchall()
        
        if not activities:
            tk.Label(activities_frame, text="No activities tracked yet. Start your first session!", 
                    font=self.normal_font, bg='white', fg='#7f8c8d').pack(pady=20)
        else:
            for activity in activities:
                activity_item = tk.Frame(activities_frame, bg='#ecf0f1', relief='raised', bd=1)
                activity_item.pack(fill='x', padx=10, pady=5)
                
                tk.Label(activity_item, text=activity[0], font=self.normal_font, 
                        bg='#ecf0f1', fg='#2c3e50', anchor='w').pack(side='left', padx=10, pady=5)
                        
                tk.Label(activity_item, text=f"{self.format_duration(activity[1])} (+{activity[2]} XP)", 
                        font=self.normal_font, bg='#ecf0f1', fg='#27ae60').pack(side='right', padx=10, pady=5)
                        
    def create_quick_actions(self):
        """Create quick action buttons"""
        actions_frame = tk.Frame(self.content_frame, bg='#f0f2f5')
        actions_frame.pack(fill='x', pady=10)
        
        quick_start_btn = tk.Button(actions_frame, text="🚀 Quick Start Session", 
                                   font=self.header_font, bg='#3498db', fg='white',
                                   command=lambda: self.show_page("tracker"), 
                                   padx=20, pady=10, cursor='hand2')
        quick_start_btn.pack(side='left', padx=10)
        
        analytics_btn = tk.Button(actions_frame, text="📊 View Analytics", 
                                 font=self.header_font, bg='#9b59b6', fg='white',
                                 command=lambda: self.show_page("analytics"), 
                                 padx=20, pady=10, cursor='hand2')
        analytics_btn.pack(side='left', padx=10)
        
    def create_tracker(self):
        """Create activity tracker page"""
        # Header
        header = tk.Label(self.content_frame, text="Activity Tracker", 
                         font=self.title_font, bg='#f0f2f5', fg='#2c3e50')
        header.pack(pady=10)
        
        # Timer display
        timer_frame = tk.Frame(self.content_frame, bg='white', relief='raised', bd=3)
        timer_frame.pack(pady=20)
        
        self.timer_label = tk.Label(timer_frame, text="00:00:00", 
                                   font=font.Font(size=36, weight='bold'),
                                   bg='white', fg='#2c3e50')
        self.timer_label.pack(padx=50, pady=30)
        
        # Activity input
        input_frame = tk.Frame(self.content_frame, bg='#f0f2f5')
        input_frame.pack(pady=20)
        
        tk.Label(input_frame, text="What are you working on?", 
                font=self.header_font, bg='#f0f2f5', fg='#2c3e50').pack(pady=5)
                
        self.activity_entry = tk.Entry(input_frame, textvariable=self.current_activity,
                                      font=self.normal_font, width=40, justify='center')
        self.activity_entry.pack(pady=10)
        
        # Category selection
        tk.Label(input_frame, text="Category:", 
                font=self.normal_font, bg='#f0f2f5', fg='#2c3e50').pack(pady=5)
                
        self.category_var = tk.StringVar(value="Work")
        category_combo = ttk.Combobox(input_frame, textvariable=self.category_var,
                                     values=["Work", "Study", "Exercise", "Personal", "Other"],
                                     state="readonly", width=20)
        category_combo.pack(pady=5)
        
        # Control buttons
        controls_frame = tk.Frame(self.content_frame, bg='#f0f2f5')
        controls_frame.pack(pady=20)
        
        self.start_btn = tk.Button(controls_frame, text="▶️ Start Session", 
                                  font=self.header_font, bg='#27ae60', fg='white',
                                  command=self.toggle_tracking, padx=30, pady=10, cursor='hand2')
        self.start_btn.pack(side='left', padx=10)
        
        self.stop_btn = tk.Button(controls_frame, text="⏹️ Stop Session", 
                                 font=self.header_font, bg='#e74c3c', fg='white',
                                 command=self.toggle_tracking, state='disabled',
                                 padx=30, pady=10, cursor='hand2')
        self.stop_btn.pack(side='left', padx=10)
        
        # XP Preview
        self.xp_preview = tk.Label(self.content_frame, text="", 
                                  font=self.normal_font, bg='#f0f2f5', fg='#f39c12')
        self.xp_preview.pack(pady=10)
        
    def create_analytics(self):
        """Create analytics page"""
        header = tk.Label(self.content_frame, text="Analytics Dashboard", 
                         font=self.title_font, bg='#f0f2f5', fg='#2c3e50')
        header.pack(pady=10)
        
        # Weekly overview
        weekly_frame = tk.LabelFrame(self.content_frame, text="Weekly Overview", 
                                   font=self.header_font, bg='white', fg='#2c3e50')
        weekly_frame.pack(fill='x', pady=10, padx=10)
        
        self.create_weekly_chart(weekly_frame)
        
        # Top activities
        top_frame = tk.LabelFrame(self.content_frame, text="Top Activities", 
                                font=self.header_font, bg='white', fg='#2c3e50')
        top_frame.pack(fill='both', expand=True, pady=10, padx=10)
        
        self.create_top_activities(top_frame)
        
    def create_weekly_chart(self, parent):
        """Create weekly activity chart"""
        # Get data for last 7 days
        end_date = datetime.date.today()
        start_date = end_date - datetime.timedelta(days=6)
        
        chart_frame = tk.Frame(parent, bg='white')
        chart_frame.pack(fill='x', padx=10, pady=10)
        
        for i in range(7):
            date = start_date + datetime.timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            
            # Get activities for this date
            self.c.execute("SELECT SUM(duration) FROM activities WHERE date = ?", (date_str,))
            result = self.c.fetchone()
            total_seconds = result[0] if result[0] else 0
            
            # Create bar representation
            day_frame = tk.Frame(chart_frame, bg='white')
            day_frame.pack(side='left', fill='y', expand=True, padx=2)
            
            tk.Label(day_frame, text=date.strftime('%a'), 
                    font=self.normal_font, bg='white', fg='#2c3e50').pack()
                    
            # Visual bar (simplified)
            bar_height = min(100, (total_seconds // 60) * 2)  # Scale for display
            bar = tk.Frame(day_frame, bg='#3498db', height=bar_height, width=30)
            bar.pack(pady=5)
            
            tk.Label(day_frame, text=f"{total_seconds//3600}h {(total_seconds//60)%60}m", 
                    font=font.Font(size=8), bg='white', fg='#7f8c8d').pack()
            
    def create_top_activities(self, parent):
        """Show top activities by duration"""
        self.c.execute("""SELECT name, SUM(duration), COUNT(*) 
                         FROM activities 
                         GROUP BY name 
                         ORDER BY SUM(duration) DESC 
                         LIMIT 5""")
        top_activities = self.c.fetchall()
        
        if not top_activities:
            tk.Label(parent, text="No activities to analyze yet.", 
                    font=self.normal_font, bg='white', fg='#7f8c8d').pack(pady=20)
            return
            
        for i, (name, total_duration, count) in enumerate(top_activities, 1):
            activity_frame = tk.Frame(parent, bg='#ecf0f1', relief='groove', bd=1)
            activity_frame.pack(fill='x', padx=10, pady=5)
            
            rank_label = tk.Label(activity_frame, text=f"#{i}", 
                                 font=self.header_font, bg='#ecf0f1', fg='#e74c3c', width=3)
            rank_label.pack(side='left', padx=10, pady=10)
            
            name_label = tk.Label(activity_frame, text=name, 
                                 font=self.normal_font, bg='#ecf0f1', fg='#2c3e50', anchor='w')
            name_label.pack(side='left', fill='x', expand=True, padx=10, pady=10)
            
            stats_label = tk.Label(activity_frame, text=f"{self.format_duration(total_duration)} • {count} sessions", 
                                  font=self.normal_font, bg='#ecf0f1', fg='#7f8c8d')
            stats_label.pack(side='right', padx=10, pady=10)
            
    def create_sleep_page(self):
        """Create sleep tracking page"""
        header = tk.Label(self.content_frame, text="Sleep Tracker", 
                         font=self.title_font, bg='#f0f2f5', fg='#2c3e50')
        header.pack(pady=10)
        
        # Sleep goal card
        goal_frame = tk.Frame(self.content_frame, bg='#2c3e50', relief='raised', bd=3)
        goal_frame.pack(fill='x', padx=20, pady=20)
        
        tk.Label(goal_frame, text="🌙 Sleep Goal: 8 Hours", 
                font=self.header_font, bg='#2c3e50', fg='white').pack(pady=20)
                
        log_sleep_btn = tk.Button(goal_frame, text="Log Sleep Time", 
                                 font=self.header_font, bg='#3498db', fg='white',
                                 command=self.log_sleep, padx=20, pady=10, cursor='hand2')
        log_sleep_btn.pack(pady=10)
        
        # Recent sleep logs
        sleep_frame = tk.LabelFrame(self.content_frame, text="Recent Sleep Logs", 
                                  font=self.header_font, bg='white', fg='#2c3e50')
        sleep_frame.pack(fill='both', expand=True, pady=20, padx=20)
        
        self.display_sleep_logs(sleep_frame)
        
    def create_achievements(self):
        """Create achievements page"""
        header = tk.Label(self.content_frame, text="Achievements & Rewards", 
                         font=self.title_font, bg='#f0f2f5', fg='#2c3e50')
        header.pack(pady=10)
        
        achievements = [
            ("🎯", "First Step", "Complete your first activity", self.check_first_activity),
            ("⏰", "Time Master", "Track 10 hours total", lambda: self.total_hours.get() >= 10),
            ("📈", "Level Up", "Reach Level 5", lambda: self.user_level.get() >= 5),
            ("🔥", "Consistency", "Maintain 7-day streak", lambda: self.user_streak.get() >= 7),
            ("💪", "Dedication", "Complete 50 activities", self.check_fifty_activities),
            ("🏆", "Expert", "Reach Level 10", lambda: self.user_level.get() >= 10)
        ]
        
        # Create achievement grid
        grid_frame = tk.Frame(self.content_frame, bg='#f0f2f5')
        grid_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        for i, (emoji, title, desc, check_func) in enumerate(achievements):
            row, col = divmod(i, 2)
            
            unlocked = check_func()
            bg_color = '#f39c12' if unlocked else '#95a5a6'
            fg_color = 'white' if unlocked else '#2c3e50'
            
            achievement_frame = tk.Frame(grid_frame, bg=bg_color, relief='raised', bd=3)
            achievement_frame.grid(row=row, column=col, padx=10, pady=10, sticky='ew')
            grid_frame.columnconfigure(col, weight=1)
            
            tk.Label(achievement_frame, text=emoji, font=font.Font(size=24), 
                    bg=bg_color).pack(pady=10)
            tk.Label(achievement_frame, text=title, font=self.header_font, 
                    bg=bg_color, fg=fg_color).pack()
            tk.Label(achievement_frame, text=desc, font=self.normal_font, 
                    bg=bg_color, fg=fg_color, wraplength=200).pack(pady=5)
                    
            if unlocked:
                tk.Label(achievement_frame, text="✅ UNLOCKED", font=self.normal_font, 
                        bg=bg_color, fg='white').pack(pady=5)
                        
    def create_profile(self):
        """Create user profile page"""
        header = tk.Label(self.content_frame, text="User Profile", 
                         font=self.title_font, bg='#f0f2f5', fg='#2c3e50')
        header.pack(pady=10)
        
        # Profile card
        profile_frame = tk.Frame(self.content_frame, bg='white', relief='raised', bd=3)
        profile_frame.pack(fill='x', padx=20, pady=20)
        
        tk.Label(profile_frame, text="👤", font=font.Font(size=48), 
                bg='white').pack(pady=20)
        tk.Label(profile_frame, text="Productivity Master", font=self.header_font, 
                bg='white', fg='#2c3e50').pack()
        tk.Label(profile_frame, text=f"Level {self.user_level.get()} • {self.user_xp.get()} XP", 
                font=self.normal_font, bg='white', fg='#7f8c8d').pack(pady=5)
        
        # Stats
        stats_frame = tk.LabelFrame(self.content_frame, text="Statistics", 
                                  font=self.header_font, bg='white', fg='#2c3e50')
        stats_frame.pack(fill='x', padx=20, pady=20)
        
        user_stats = [
            ("Total Hours Tracked", f"{self.total_hours.get():.1f} hours"),
            ("Activities Completed", self.get_activity_count()),
            ("Current Streak", f"{self.user_streak.get()} days"),
            ("Average Session", f"{self.get_average_session():.1f} minutes")
        ]
        
        for stat_name, stat_value in user_stats:
            stat_row = tk.Frame(stats_frame, bg='#ecf0f1')
            stat_row.pack(fill='x', padx=10, pady=5)
            
            tk.Label(stat_row, text=stat_name, font=self.normal_font, 
                    bg='#ecf0f1', fg='#2c3e50', anchor='w').pack(side='left', padx=10, pady=10)
            tk.Label(stat_row, text=str(stat_value), font=self.normal_font, 
                    bg='#ecf0f1', fg='#3498db').pack(side='right', padx=10, pady=10)
        
    def toggle_tracking(self):
        """Start or stop activity tracking"""
        if not self.is_tracking:
            if not self.current_activity.get().strip():
                messagebox.showwarning("Warning", "Please enter an activity name!")
                return
                
            # Start tracking
            self.is_tracking = True
            self.start_time = time.time()
            self.session_time = 0
            
            self.start_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            
            # Start timer thread
            self.timer_thread = threading.Thread(target=self.update_timer, daemon=True)
            self.timer_thread.start()
            
        else:
            # Stop tracking
            self.is_tracking = False
            self.save_activity()
            
            self.start_btn.config(state='normal')
            self.stop_btn.config(state='disabled')
            
    def update_timer(self):
        """Update timer display in separate thread"""
        while self.is_tracking:
            self.session_time = int(time.time() - self.start_time)
            
            # Update UI in main thread
            self.root.after(0, self.update_timer_display)
            time.sleep(1)
            
    def update_timer_display(self):
        """Update timer display and XP preview"""
        if hasattr(self, 'timer_label'):
            self.timer_label.config(text=self.format_duration(self.session_time))
            
        if hasattr(self, 'xp_preview'):
            xp_to_earn = (self.session_time // 60) * 5
            self.xp_preview.config(text=f"XP to earn: +{xp_to_earn}")
            
    def save_activity(self):
        """Save completed activity to database"""
        if self.session_time < 60:  # Less than 1 minute
            messagebox.showinfo("Activity Not Saved", "Session too short to save.")
            return
            
        activity_name = self.current_activity.get().strip()
        category = self.category_var.get()
        xp_earned = (self.session_time // 60) * 5
        
        # Save to database
        self.c.execute("""INSERT INTO activities 
                         (name, start_time, end_time, duration, xp_earned, category, date)
                         VALUES (?, ?, ?, ?, ?, ?, ?)""",
                      (activity_name, 
                       datetime.datetime.fromtimestamp(self.start_time).isoformat(),
                       datetime.datetime.now().isoformat(),
                       self.session_time, xp_earned, category,
                       datetime.date.today().isoformat()))
        
        # Update user progress
        new_xp = self.user_xp.get() + xp_earned
        new_level = self.calculate_level(new_xp)
        new_hours = self.total_hours.get() + (self.session_time / 3600)
        
        self.user_xp.set(new_xp)
        self.user_level.set(new_level)
        self.total_hours.set(new_hours)
        
        self.save_user_progress()
        self.conn.commit()
        
        messagebox.showinfo("Activity Saved", 
                           f"'{activity_name}' saved!\n+{xp_earned} XP earned!")
        
        # Clear activity name
        self.current_activity.set("")
        
    def log_sleep(self):
        """Log sleep time"""
        sleep_time = datetime.datetime.now()
        
        # Simple sleep logging (can be enhanced)
        self.c.execute("""INSERT INTO sleep_log (sleep_time, wake_time, duration, date)
                         VALUES (?, ?, ?, ?)""",
                      (sleep_time.isoformat(),
                       (sleep_time + datetime.timedelta(hours=8)).isoformat(),
                       8.0, datetime.date.today().isoformat()))
        
        self.conn.commit()
        messagebox.showinfo("Sleep Logged", f"Sleep time recorded: {sleep_time.strftime('%H:%M')}")
        
    def display_sleep_logs(self, parent):
        """Display recent sleep logs"""
        self.c.execute("SELECT sleep_time, duration, date FROM sleep_log ORDER BY id DESC LIMIT 7")
        sleep_logs = self.c.fetchall()
        
        if not sleep_logs:
            tk.Label(parent, text="No sleep data logged yet.", 
                    font=self.normal_font, bg='white', fg='#7f8c8d').pack(pady=20)
            return
            
        for log in sleep_logs:
            log_frame = tk.Frame(parent, bg='#ecf0f1', relief='groove', bd=1)
            log_frame.pack(fill='x', padx=10, pady=5)
            
            sleep_time = datetime.datetime.fromisoformat(log[0])
            tk.Label(log_frame, text=f"🌙 {sleep_time.strftime('%Y-%m-%d %H:%M')}", 
                    font=self.normal_font, bg='#ecf0f1', fg='#2c3e50', anchor='w').pack(side='left', padx=10, pady=10)
            tk.Label(log_frame, text=f"{log[1]} hours", 
                    font=self.normal_font, bg='#ecf0f1', fg='#27ae60').pack(side='right', padx=10, pady=10)
    
    # Utility methods
    def format_duration(self, seconds):
        """Format duration in seconds to HH:MM:SS"""
        if seconds is None:
            return "00:00:00"
        
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{int(hours):02}:{int(minutes):02}:{int(secs):02}"
if  __name__ == "__main__":
     app = ProductivityTracker()
     app.root.mainloop()