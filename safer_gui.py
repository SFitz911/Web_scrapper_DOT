#!/usr/bin/env python3
"""
SAFER Scraper GUI - A modern gray-themed GUI for searching DOT SAFER database
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
from datetime import datetime, timedelta
from safer import CompanySnapshot
from safer.exceptions import SAFERUnreachableException, CompanySnapshotNotFoundException


class GrayTheme:
    """Gray theme color scheme"""
    BG_PRIMARY = "#3a3a3a"
    BG_SECONDARY = "#4a4a4a"
    BG_TERTIARY = "#5a5a5a"
    FG_PRIMARY = "#ffffff"
    FG_SECONDARY = "#d0d0d0"
    ACCENT = "#6c757d"
    ACCENT_HOVER = "#5a6268"
    SUCCESS = "#28a745"
    WARNING = "#ffc107"
    ERROR = "#dc3545"
    BORDER = "#6a6a6a"


class SAFERGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SAFER Scraper - DOT Database Search")
        self.root.geometry("1200x800")
        self.root.configure(bg=GrayTheme.BG_PRIMARY)
        
        # Initialize client
        self.client = CompanySnapshot()
        self.search_results = []
        self.current_company = None
        self.search_timer_start = None
        self.timer_running = False
        self.final_time = None  # Store final time when stopped
        
        # Configure styles
        self.setup_styles()
        
        # Create GUI
        self.create_widgets()
        
        # Start timer update
        self.update_timer()
    
    def setup_styles(self):
        """Configure ttk styles for gray theme"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Dark.TFrame', background=GrayTheme.BG_PRIMARY)
        style.configure('Dark.TLabel', background=GrayTheme.BG_PRIMARY, 
                       foreground=GrayTheme.FG_PRIMARY, font=('Segoe UI', 10))
        style.configure('Dark.TButton', background=GrayTheme.ACCENT, 
                       foreground=GrayTheme.FG_PRIMARY, font=('Segoe UI', 10, 'bold'),
                       borderwidth=0, focuscolor='none', padding=10)
        style.map('Dark.TButton', 
                 background=[('active', GrayTheme.ACCENT_HOVER),
                            ('pressed', GrayTheme.ACCENT_HOVER)])
        style.configure('Dark.TEntry', fieldbackground=GrayTheme.BG_SECONDARY,
                       foreground=GrayTheme.FG_PRIMARY, borderwidth=1,
                       relief='solid', insertcolor=GrayTheme.FG_PRIMARY,
                       padding=8, font=('Segoe UI', 10))
        style.configure('Dark.Treeview', background=GrayTheme.BG_SECONDARY,
                       foreground=GrayTheme.FG_PRIMARY, fieldbackground=GrayTheme.BG_SECONDARY,
                       borderwidth=0, font=('Segoe UI', 9))
        style.configure('Dark.Treeview.Heading', background=GrayTheme.BG_TERTIARY,
                       foreground=GrayTheme.FG_PRIMARY, font=('Segoe UI', 9, 'bold'))
        style.map('Dark.Treeview', 
                 background=[('selected', GrayTheme.ACCENT)],
                 foreground=[('selected', GrayTheme.FG_PRIMARY)])
    
    def create_widgets(self):
        """Create and arrange all GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, style='Dark.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        header_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(header_frame, text="🚛 SAFER Scraper", 
                              font=('Segoe UI', 24, 'bold'),
                              bg=GrayTheme.BG_PRIMARY, fg=GrayTheme.FG_PRIMARY)
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = tk.Label(header_frame, 
                                 text="Department of Transportation Safety Database",
                                 font=('Segoe UI', 10),
                                 bg=GrayTheme.BG_PRIMARY, fg=GrayTheme.FG_SECONDARY)
        subtitle_label.pack(side=tk.LEFT, padx=(15, 0))
        
        # Search section
        search_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        search_frame.pack(fill=tk.X, pady=(0, 15))
        
        search_label = ttk.Label(search_frame, text="Search Company:", style='Dark.TLabel')
        search_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_entry = ttk.Entry(search_frame, style='Dark.TEntry', width=40)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
        self.search_entry.bind('<Return>', lambda e: self.start_search())
        
        self.search_button = ttk.Button(search_frame, text="🔍 Search", 
                                       style='Dark.TButton', command=self.start_search)
        self.search_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Timer and status
        status_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.timer_label = tk.Label(status_frame, text="⏱️ Timer: 00:00:00",
                                    font=('Segoe UI', 11, 'bold'),
                                    bg=GrayTheme.BG_PRIMARY, fg=GrayTheme.SUCCESS)
        self.timer_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.status_label = tk.Label(status_frame, text="Ready",
                                     font=('Segoe UI', 10),
                                     bg=GrayTheme.BG_PRIMARY, fg=GrayTheme.FG_SECONDARY)
        self.status_label.pack(side=tk.LEFT)
        
        self.results_count_label = tk.Label(status_frame, text="Results: 0",
                                           font=('Segoe UI', 10, 'bold'),
                                           bg=GrayTheme.BG_PRIMARY, fg=GrayTheme.FG_PRIMARY)
        self.results_count_label.pack(side=tk.RIGHT)
        
        # Main content area (two panes)
        paned_window = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True)
        
        # Left pane - Results list
        results_frame = ttk.Frame(paned_window, style='Dark.TFrame')
        paned_window.add(results_frame, weight=1)
        
        results_header = tk.Label(results_frame, text="📋 Search Results",
                                 font=('Segoe UI', 12, 'bold'),
                                 bg=GrayTheme.BG_SECONDARY, fg=GrayTheme.FG_PRIMARY,
                                 pady=10)
        results_header.pack(fill=tk.X)
        
        # Treeview for results
        tree_frame = ttk.Frame(results_frame, style='Dark.TFrame')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.results_tree = ttk.Treeview(tree_frame, style='Dark.Treeview',
                                        columns=('Name', 'USDOT', 'Location'),
                                        show='headings', height=20)
        self.results_tree.heading('Name', text='Company Name')
        self.results_tree.heading('USDOT', text='USDOT')
        self.results_tree.heading('Location', text='Location')
        self.results_tree.column('Name', width=300, anchor='w')
        self.results_tree.column('USDOT', width=120, anchor='center')
        self.results_tree.column('Location', width=200, anchor='w')
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Configure treeview selection
        self.results_tree.config(selectmode='browse')
        
        # Scrollbar for treeview
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL,
                                      command=self.results_tree.yview)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        # Bind selection event
        self.results_tree.bind('<<TreeviewSelect>>', self.on_result_select)
        
        # Right pane - Company details
        details_frame = ttk.Frame(paned_window, style='Dark.TFrame')
        paned_window.add(details_frame, weight=1)
        
        details_header = tk.Label(details_frame, text="📊 Company Details",
                                 font=('Segoe UI', 12, 'bold'),
                                 bg=GrayTheme.BG_SECONDARY, fg=GrayTheme.FG_PRIMARY,
                                 pady=10)
        details_header.pack(fill=tk.X)
        
        # Details text area
        self.details_text = scrolledtext.ScrolledText(details_frame,
                                                     bg=GrayTheme.BG_SECONDARY,
                                                     fg=GrayTheme.FG_PRIMARY,
                                                     font=('Consolas', 10),
                                                     wrap=tk.WORD,
                                                     borderwidth=1,
                                                     relief='solid',
                                                     padx=10,
                                                     pady=10)
        self.details_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.details_text.insert('1.0', 'Select a company from the results to view details...')
        self.details_text.config(state=tk.DISABLED)
        
        # Configure paned window sash
        paned_window.sashpos(0, 600)
    
    def update_timer(self):
        """Update the timer display - updates every second while running"""
        if self.timer_running and self.search_timer_start:
            # Timer is running - update continuously
            elapsed = datetime.now() - self.search_timer_start
            total_seconds = int(elapsed.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            timer_text = f"⏱️ Timer: {hours:02d}:{minutes:02d}:{seconds:02d}"
            self.timer_label.config(text=timer_text, fg=GrayTheme.SUCCESS)
        elif not self.timer_running and self.final_time:
            # Timer stopped - show final time in green
            self.timer_label.config(text=f"⏱️ Timer: {self.final_time}", fg=GrayTheme.SUCCESS)
        elif not self.timer_running and not self.final_time:
            # Initial state - show 00:00:00
            self.timer_label.config(text="⏱️ Timer: 00:00:00", fg=GrayTheme.SUCCESS)
        self.root.after(1000, self.update_timer)
    
    def start_search(self):
        """Start the search in a separate thread"""
        search_term = self.search_entry.get().strip()
        if not search_term:
            messagebox.showwarning("Warning", "Please enter a company name to search.")
            return
        
        # Disable search button
        self.search_button.config(state=tk.DISABLED)
        self.search_entry.config(state=tk.DISABLED)
        
        # Clear previous results
        self.results_tree.delete(*self.results_tree.get_children())
        self.search_results = []
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete('1.0', tk.END)
        self.details_text.insert('1.0', f'Searching for "{search_term}"...\nPlease wait...')
        self.details_text.config(state=tk.DISABLED)
        
        # Reset and start timer
        self.timer_running = False  # Stop any existing timer first
        self.final_time = None  # Clear final time for new search
        self.search_timer_start = datetime.now()
        self.timer_running = True
        self.status_label.config(text=f"Searching for: {search_term}", fg=GrayTheme.WARNING)
        # Timer will start updating automatically via update_timer()
        
        # Start search in thread
        thread = threading.Thread(target=self.perform_search, args=(search_term,), daemon=True)
        thread.start()
    
    def perform_search(self, search_term):
        """Perform the actual search (runs in separate thread)"""
        try:
            results = self.client.search(search_term)
            # Convert SearchResultSet to list - use list comprehension for reliability
            result_count = len(results)
            print(f"Found {result_count} results")
            
            # Convert to list using list() constructor which handles iterables properly
            try:
                result_list = [results[i] for i in range(result_count)]
            except Exception as e:
                print(f"Error converting results using indexing: {e}")
                # Fallback: try to convert using list() directly
                try:
                    result_list = list(results)
                except Exception as e2:
                    print(f"Error converting results using list(): {e2}")
                    result_list = []
                    # Try iterating manually
                    for result in results:
                        result_list.append(result)
            
            print(f"Converted to list with {len(result_list)} items")
            self.search_results = result_list
            
            # Update UI in main thread
            self.root.after(0, self.update_results, result_list)
        except SAFERUnreachableException as e:
            self.root.after(0, self.search_error, f"SAFER website is unreachable: {str(e)}")
        except Exception as e:
            self.root.after(0, self.search_error, f"Error during search: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def update_results(self, results):
        """Update the results display"""
        # Stop timer and calculate final time
        if self.search_timer_start:
            elapsed = datetime.now() - self.search_timer_start
            total_seconds = int(elapsed.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            self.final_time = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            self.final_time = "00:00:00"
            total_seconds = 0
        
        # Stop timer - it will show final time in green via update_timer()
        self.timer_running = False
        
        # Update status
        self.status_label.config(text=f"Search completed in {total_seconds}s", 
                                fg=GrayTheme.SUCCESS)
        self.results_count_label.config(text=f"Results: {len(results)}")
        
        # Populate treeview - clear existing items first
        self.results_tree.delete(*self.results_tree.get_children())
        
        # Populate treeview with results
        inserted_count = 0
        for idx, result in enumerate(results):
            try:
                name = getattr(result, 'name', 'N/A') or 'N/A'
                usdot = getattr(result, 'usdot', 'N/A') or 'N/A'
                location = getattr(result, 'location', 'N/A') or 'N/A'
                
                self.results_tree.insert('', tk.END, values=(name, usdot, location))
                inserted_count += 1
            except Exception as e:
                print(f"Error inserting result {idx}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        print(f"Inserted {inserted_count} items into treeview")
        
        # Force treeview to update
        self.results_tree.update_idletasks()
        
        # Enable search button
        self.search_button.config(state=tk.NORMAL)
        self.search_entry.config(state=tk.NORMAL)
        
        # Update details
        if len(results) > 0:
            self.details_text.config(state=tk.NORMAL)
            self.details_text.delete('1.0', tk.END)
            self.details_text.insert('1.0', 
                f'Search completed successfully!\n'
                f'Found {len(results)} result(s).\n\n'
                f'Click on a company in the results list to view detailed information.'
            )
            self.details_text.config(state=tk.DISABLED)
        else:
            self.details_text.config(state=tk.NORMAL)
            self.details_text.delete('1.0', tk.END)
            self.details_text.insert('1.0', 'No results found for your search.')
            self.details_text.config(state=tk.DISABLED)
    
    def search_error(self, error_message):
        """Handle search errors"""
        # Stop timer and show final time in green
        if self.search_timer_start:
            elapsed = datetime.now() - self.search_timer_start
            total_seconds = int(elapsed.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            self.final_time = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            self.final_time = "00:00:00"
        
        # Stop timer - it will show final time in green via update_timer()
        self.timer_running = False
        self.status_label.config(text="Error occurred", fg=GrayTheme.ERROR)
        self.search_button.config(state=tk.NORMAL)
        self.search_entry.config(state=tk.NORMAL)
        messagebox.showerror("Search Error", error_message)
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete('1.0', tk.END)
        self.details_text.insert('1.0', f'Error: {error_message}')
        self.details_text.config(state=tk.DISABLED)
    
    def on_result_select(self, event):
        """Handle result selection"""
        selection = self.results_tree.selection()
        if not selection:
            return
        
        item = self.results_tree.item(selection[0])
        values = item['values']
        
        if not values:
            return
        
        usdot = values[1]  # USDOT is in the second column
        result_index = self.results_tree.index(selection[0])
        
        if result_index < len(self.search_results):
            selected_result = self.search_results[result_index]
            self.load_company_details(selected_result)
    
    def load_company_details(self, search_result):
        """Load and display company details"""
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete('1.0', tk.END)
        self.details_text.insert('1.0', 'Loading company details...\nPlease wait...')
        self.details_text.config(state=tk.DISABLED)
        
        # Load details in thread
        thread = threading.Thread(target=self.fetch_company_details, 
                                 args=(search_result,), daemon=True)
        thread.start()
    
    def fetch_company_details(self, search_result):
        """Fetch company details (runs in separate thread)"""
        try:
            company = search_result.get_company_snapshot()
            self.root.after(0, self.display_company_details, company, search_result)
        except CompanySnapshotNotFoundException:
            self.root.after(0, self.company_error, "Company details not found")
        except Exception as e:
            self.root.after(0, self.company_error, f"Error loading details: {str(e)}")
    
    def format_date(self, date_obj):
        """Safely format a date object"""
        if date_obj and hasattr(date_obj, 'strftime'):
            try:
                return date_obj.strftime('%Y-%m-%d')
            except:
                return str(date_obj)
        return 'N/A'
    
    def display_company_details(self, company, search_result):
        """Display company details in the text area"""
        self.current_company = company
        
        # Format company details
        details = f"""
╔═══════════════════════════════════════════════════════════════╗
║                    COMPANY INFORMATION                        ║
╚═══════════════════════════════════════════════════════════════╝

📌 BASIC INFORMATION
─────────────────────────────────────────────────────────────────
  Legal Name:          {company.legal_name or 'N/A'}
  DBA Name:            {company.dba_name or 'N/A'}
  USDOT Number:        {company.usdot or 'N/A'}
  Entity Type:         {company.entity_type or 'N/A'}
  Operating Status:    {company.operating_authority_status_status or 'N/A'}

📍 ADDRESS INFORMATION
─────────────────────────────────────────────────────────────────
  Physical Address:    {company.physical_address or 'N/A'}
  Mailing Address:     {company.mailing_address or 'N/A'}
  Phone:               {company.phone_number or 'N/A'}

🚛 OPERATIONS
─────────────────────────────────────────────────────────────────
  Carrier Operation:   {', '.join(company.carrier_operation) if company.carrier_operation else 'N/A'}
  Operation Class:     {', '.join(company.operation_classification) if company.operation_classification else 'N/A'}
  Cargo Carried:       {', '.join(company.cargo_carried) if company.cargo_carried else 'N/A'}
  Power Units:         {company.power_units or 'N/A'}
  Drivers:             {company.drivers or 'N/A'}

📋 IDENTIFICATION
─────────────────────────────────────────────────────────────────
  State Carrier ID:    {company.state_carrier_id or 'N/A'}
  MC/MX/FF Numbers:    {company.mc_mx_ff_numbers or 'N/A'}
  DUNS Number:         {company.duns_number or 'N/A'}

📅 DATES
─────────────────────────────────────────────────────────────────
  Latest Update:       {self.format_date(company.latest_update)}
  MCS-150 Form Date:   {self.format_date(company.mcs_150_form_date)}
  Out of Service:      {self.format_date(company.out_of_service_date)}
  Safety Rating Date:  {self.format_date(company.safety_rating_date)}

⭐ SAFETY RATING
─────────────────────────────────────────────────────────────────
  Safety Rating:       {company.safety_rating or 'N/A'}
  Safety Type:         {company.safety_type or 'N/A'}
  Safety Review Date:  {self.format_date(company.safety_review_data)}

🚨 UNITED STATES INSPECTIONS
─────────────────────────────────────────────────────────────────
"""
        
        if company.united_states_inspections:
            us_insp = company.united_states_inspections
            details += f"""  Vehicle Inspections:     {us_insp.get('vehicle', {}).get('inspections', 'N/A')}
  Vehicle OOS:             {us_insp.get('vehicle', {}).get('out_of_service', 'N/A')} ({us_insp.get('vehicle', {}).get('out_of_service_percent', 'N/A')})
  Driver Inspections:      {us_insp.get('driver', {}).get('inspections', 'N/A')}
  Driver OOS:              {us_insp.get('driver', {}).get('out_of_service', 'N/A')} ({us_insp.get('driver', {}).get('out_of_service_percent', 'N/A')})
  Hazmat Inspections:      {us_insp.get('hazmat', {}).get('inspections', 'N/A')}
  Hazmat OOS:              {us_insp.get('hazmat', {}).get('out_of_service', 'N/A')} ({us_insp.get('hazmat', {}).get('out_of_service_percent', 'N/A')})
"""
        else:
            details += "  No inspection data available\n"
        
        details += """
🚗 UNITED STATES CRASHES
─────────────────────────────────────────────────────────────────
"""
        if company.united_states_crashes:
            us_crash = company.united_states_crashes
            details += f"""  Fatal:                   {us_crash.get('fatal', 'N/A')}
  Injury:                  {us_crash.get('injury', 'N/A')}
  Tow:                     {us_crash.get('tow', 'N/A')}
  Total:                   {us_crash.get('total', 'N/A')}
"""
        else:
            details += "  No crash data available\n"
        
        if company.mcs_150_mileage_year:
            details += f"""
📊 MCS-150 MILEAGE YEAR
─────────────────────────────────────────────────────────────────
  Year:                   {company.mcs_150_mileage_year.get('year', 'N/A')}
  Mileage:                {company.mcs_150_mileage_year.get('mileage', 'N/A'):,} miles
"""
        
        details += f"""
🔗 URL
─────────────────────────────────────────────────────────────────
  {company.url}

═══════════════════════════════════════════════════════════════
"""
        
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete('1.0', tk.END)
        self.details_text.insert('1.0', details)
        self.details_text.config(state=tk.DISABLED)
    
    def company_error(self, error_message):
        """Handle company detail loading errors"""
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete('1.0', tk.END)
        self.details_text.insert('1.0', f'Error: {error_message}')
        self.details_text.config(state=tk.DISABLED)


def main():
    """Main entry point"""
    root = tk.Tk()
    app = SAFERGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

