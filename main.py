import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import ttkbootstrap as tb
from ttkbootstrap.constants import *
import pandas as pd
import os
import numpy as np
import time
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

class DataCleaningApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Cleaning Assistant")
        self.root.geometry("1400x800")
        
        # Apply ttkbootstrap theme
        self.style = tb.Style("darkly")
        self.current_theme = "darkly"
        
        self.data = None
        self.original_data = None
        self.current_page = 0
        self.rows_per_page = 100
        self.filtered_data = None
        self.operation_history = []  # Track operations for undo
        self.pending_changes = {}  # Track pending changes before applying
        
        self.setup_ui()
        
    def setup_ui(self):
        # ==================== HEADER ====================
        header_frame = tb.Frame(self.root, bootstyle="primary")
        header_frame.pack(fill="x", padx=15, pady=(10, 5))
        
        # Logo and title
        title_frame = tb.Frame(header_frame)
        title_frame.pack(side="left", padx=20, pady=10)
        
        tb.Label(
            title_frame, 
            text="🧹", 
            font=("Segoe UI", 28)
        ).pack(side="left")
        
        tb.Label(
            title_frame, 
            text="Data Cleaning Assistant", 
            font=("Segoe UI", 20, "bold"),
            bootstyle="inverse-primary"
        ).pack(side="left", padx=10)
        
        # File info
        self.file_label = tb.Label(
            header_frame,
            text="📭 No file loaded",
            font=("Segoe UI", 10),
            bootstyle="inverse-primary"
        )
        self.file_label.pack(side="left", padx=20, expand=True, fill="x")
        
        # Theme and status
        control_frame = tb.Frame(header_frame)
        control_frame.pack(side="right", padx=20)
        
        self.theme_btn = tb.Button(
            control_frame,
            text="🎨 Theme",
            command=self.toggle_theme,
            bootstyle="outline",
            width=10
        )
        self.theme_btn.pack(side="left", padx=5)
        
        self.status_label = tb.Label(
            control_frame,
            text="● Ready",
            bootstyle="success",
            font=("Segoe UI", 10, "bold")
        )
        self.status_label.pack(side="left", padx=5)
        
        # Debug button (added for testing)
        self.debug_btn = tb.Button(
            control_frame,
            text="🐛 Debug",
            command=self.debug_show_changes,
            bootstyle="warning-outline",
            width=10
        )
        self.debug_btn.pack(side="left", padx=5)
        
        # ==================== MAIN CONTAINER ====================
        main_container = tb.Frame(self.root)
        main_container.pack(fill="both", expand=True, padx=15, pady=10)
        
        # ==================== SIDEBAR ====================
        sidebar = tb.Frame(main_container, bootstyle="secondary", width=220)
        sidebar.pack(side="left", fill="y", padx=(0, 15))
        sidebar.pack_propagate(False)
        
        # Sidebar header
        tb.Label(
            sidebar,
            text="📋 NAVIGATION",
            font=("Segoe UI", 12, "bold"),
            bootstyle="inverse-secondary"
        ).pack(fill="x", pady=(15, 10), padx=10)
        
        # Sidebar buttons
        sidebar_buttons = [
            ("📁 File Upload", "primary", self.show_upload),
            ("👁️ Data Preview", "info", self.show_preview),
            ("📊 Statistics & Charts", "success", self.show_stats),
            ("🛠️ Operations", "warning", self.show_operations),
            ("⚙️ Settings", "secondary", self.show_settings)
        ]
        
        for text, style, command in sidebar_buttons:
            btn = tb.Button(
                sidebar,
                text=text,
                command=command,
                bootstyle=style,
                width=20
            )
            btn.pack(pady=8, padx=15, anchor="w")
        
        # Quick stats in sidebar
        tb.Frame(sidebar, height=20).pack()
        tb.Label(
            sidebar,
            text="📈 QUICK STATS",
            font=("Segoe UI", 11, "bold"),
            bootstyle="inverse-secondary"
        ).pack(fill="x", pady=(10, 5), padx=10)
        
        self.sidebar_stats = tb.Frame(sidebar)
        self.sidebar_stats.pack(fill="x", padx=15, pady=5)
        self.update_sidebar_stats()
        
        # ==================== MAIN CONTENT AREA ====================
        self.content_frame = tb.Frame(main_container)
        self.content_frame.pack(side="right", fill="both", expand=True)
        
        # Initially show upload section
        self.show_upload()
        
        # ==================== FOOTER ====================
        footer = tb.Frame(self.root, bootstyle="dark")
        footer.pack(fill="x", side="bottom", padx=15, pady=(5, 10))
        
        self.footer_label = tb.Label(
            footer,
            text="© 2025 Data Cleaning Assistant | Status: Ready",
            bootstyle="inverse-dark"
        )
        self.footer_label.pack(side="left", padx=20, pady=5)
        
        self.progress = tb.Progressbar(
            footer,
            bootstyle="success-striped",
            length=250,
            mode='determinate'
        )
        self.progress.pack(side="right", padx=20)
        
    def update_sidebar_stats(self):
        for widget in self.sidebar_stats.winfo_children():
            widget.destroy()
        
        if self.data is not None:
            stats_data = [
                ("📄 Rows:", len(self.data)),
                ("📊 Columns:", len(self.data.columns)),
                ("⚠️ Missing:", self.data.isnull().sum().sum()),
                ("✅ Clean:", self.data.notnull().sum().sum())
            ]
            
            for label_text, value in stats_data:
                frame = tb.Frame(self.sidebar_stats)
                frame.pack(fill="x", pady=3)
                
                tb.Label(frame, text=label_text, width=10, anchor="w").pack(side="left")
                tb.Label(
                    frame, 
                    text=f"{value:,}" if isinstance(value, (int, float)) else str(value),
                    font=("Arial", 9, "bold"),
                    bootstyle="success"
                ).pack(side="right")
        else:
            tb.Label(
                self.sidebar_stats,
                text="No data loaded",
                bootstyle="secondary",
                font=("Arial", 9)
            ).pack(pady=10)
    
    def show_upload(self):
        self.clear_content()
        
        title = tb.Label(
            self.content_frame,
            text="📁 File Upload & Management",
            font=("Segoe UI", 20, "bold"),
            bootstyle="default"
        )
        title.pack(pady=(20, 10))
        
        # Upload card with modern design
        upload_card = tb.Labelframe(
            self.content_frame, 
            text="Upload Your Dataset", 
            bootstyle="info",
            padding=20
        )
        upload_card.pack(pady=30, padx=80, fill="both", expand=True)
        
        # Upload icon and text
        tb.Label(
            upload_card,
            text="📂",
            font=("Segoe UI", 64),
            bootstyle="default"
        ).pack(pady=20)
        
        tb.Label(
            upload_card,
            text="Drag & Drop CSV or Excel File Here",
            font=("Segoe UI", 16),
            bootstyle="default"
        ).pack(pady=10)
        
        tb.Label(
            upload_card,
            text="or click below to browse files",
            font=("Segoe UI", 11),
            bootstyle="secondary"
        ).pack(pady=5)
        
        # Buttons frame
        btn_frame = tb.Frame(upload_card)
        btn_frame.pack(pady=30)
        
        tb.Button(
            btn_frame,
            text="📂 Browse CSV Files",
            command=lambda: self.load_file('csv'),
            bootstyle="primary",
            width=18
        ).pack(side="left", padx=10)
        
        tb.Button(
            btn_frame,
            text="📊 Browse Excel Files",
            command=lambda: self.load_file('excel'),
            bootstyle="success",
            width=18
        ).pack(side="left", padx=10)
        
        # Info panel
        info_frame = tb.Labelframe(
            self.content_frame,
            text="📋 Information",
            bootstyle="warning",
            padding=15
        )
        info_frame.pack(pady=20, padx=80, fill="x")
        
        info_text = """• Supported formats: CSV, Excel (.xlsx, .xls)
• Maximum file size: 500MB
• Preview shows first 100 rows
• All operations are reversible
• Export to multiple formats"""
        
        tb.Label(
            info_frame,
            text=info_text,
            font=("Consolas", 10),
            justify="left"
        ).pack(anchor="w")
        
        # File info display
        self.file_info_frame = tb.Frame(self.content_frame)
        self.file_info_frame.pack(pady=10, fill="x", padx=80)
        
        if self.data is not None:
            self.show_file_info("Loaded file")
    
    def show_preview(self):
        self.clear_content()
        
        if self.data is None:
            self.show_no_data_message()
            return
            
        title_frame = tb.Frame(self.content_frame)
        title_frame.pack(fill="x", padx=20, pady=(15, 10))
        
        tb.Label(
            title_frame,
            text="👁️ Data Preview & Exploration",
            font=("Segoe UI", 20, "bold")
        ).pack(side="left")
        
        # Control panel
        control_panel = tb.Labelframe(
            self.content_frame,
            text="🔧 Controls",
            bootstyle="primary",
            padding=10
        )
        control_panel.pack(fill="x", padx=20, pady=10)
        
        # Search and pagination controls
        control_frame = tb.Frame(control_panel)
        control_frame.pack(fill="x")
        
        # Search
        tb.Label(control_frame, text="🔍 Search:", font=("Segoe UI", 10)).pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        search_entry = tb.Entry(control_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side="left", padx=5)
        search_entry.bind('<KeyRelease>', self.perform_search)
        
        tb.Button(
            control_frame,
            text="Clear",
            command=self.clear_search,
            bootstyle="secondary-outline",
            width=10
        ).pack(side="left", padx=10)
        
        # Pagination controls
        pagination_frame = tb.Frame(control_frame)
        pagination_frame.pack(side="right")
        
        tb.Label(pagination_frame, text="Rows per page:").pack(side="left", padx=5)
        self.rows_var = tk.IntVar(value=self.rows_per_page)
        rows_combo = tb.Combobox(
            pagination_frame,
            textvariable=self.rows_var,
            values=[50, 100, 200, 500],
            width=8,
            state="readonly"
        )
        rows_combo.pack(side="left", padx=5)
        rows_combo.bind('<<ComboboxSelected>>', self.change_rows_per_page)
        
        # Navigation buttons
        nav_frame = tb.Frame(control_frame)
        nav_frame.pack(side="right", padx=20)
        
        self.prev_btn = tb.Button(
            nav_frame,
            text="⏮ Previous",
            command=self.prev_page,
            bootstyle="outline",
            width=10,
            state="disabled"
        )
        self.prev_btn.pack(side="left", padx=2)
        
        self.next_btn = tb.Button(
            nav_frame,
            text="Next ⏭",
            command=self.next_page,
            bootstyle="outline",
            width=10
        )
        self.next_btn.pack(side="left", padx=2)
        
        # Page info
        self.page_info_label = tb.Label(
            control_panel,
            text="",
            font=("Segoe UI", 9),
            bootstyle="info"
        )
        self.page_info_label.pack(anchor="w", pady=(5, 0))
        
        # Data table frame
        table_frame = tb.Labelframe(
            self.content_frame,
            text="📊 Data Table",
            bootstyle="secondary",
            padding=10
        )
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Create treeview with scrollbars
        self.tree = ttk.Treeview(
            table_frame,
            selectmode="extended",
            show="headings"
        )
        
        # Scrollbars
        v_scroll = tb.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scroll = tb.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Load data
        self.display_data_page()
    
    def show_stats(self):
        self.clear_content()
        
        if self.data is None:
            self.show_no_data_message()
            return
            
        title = tb.Label(
            self.content_frame,
            text="📊 Statistics & Visualizations",
            font=("Segoe UI", 20, "bold")
        )
        title.pack(pady=(20, 10))
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Tab 1: Overview Statistics
        overview_frame = tb.Frame(notebook)
        notebook.add(overview_frame, text="📈 Overview")
        
        # Main stats cards - FULLY COLORED WITHOUT BLACK BORDERS
        stats_main = tb.Frame(overview_frame)
        stats_main.pack(fill="x", padx=10, pady=10)
        
        # Calculate stats
        total_rows = len(self.data)
        total_cols = len(self.data.columns)
        missing_values = self.data.isnull().sum().sum()
        duplicate_rows = self.data.duplicated().sum()
        
        try:
            memory_usage = self.data.memory_usage(deep=True).sum() / (1024 * 1024)
            memory_text = f"{memory_usage:.2f} MB"
        except:
            memory_text = "N/A"
        
        # Data type distribution
        dtype_counts = self.data.dtypes.value_counts()
        dtype_summary = f"{len(dtype_counts)} unique types"
        
        # Create stylish cards with FULL UNIQUE COLORS (no black borders)
        # Define custom colors for each card
        card_colors = [
            "#3498db",  # Blue for Total Rows
            "#1abc9c",  # Teal for Total Columns  
            "#f39c12",  # Orange for Missing Values
            "#e74c3c",  # Red for Duplicate Rows
            "#2ecc71",  # Green for Memory Usage
            "#95a5a6"   # Gray for Data Types
        ]
        
        card_texts = ["📄 Total Rows", "📊 Total Columns", "⚠️ Missing Values", 
                     "🔁 Duplicate Rows", "💾 Memory Usage", "🔤 Data Types"]
        card_values = [total_rows, total_cols, missing_values, duplicate_rows, memory_text, dtype_summary]
        
        for i in range(6):
            # Create a custom colored frame WITHOUT border
            card = tk.Frame(stats_main, bg=card_colors[i], relief="flat", bd=0)
            card.grid(row=i//3, column=i%3, padx=10, pady=10, sticky="nsew")
            card.config(width=200, height=120)
            
            # Icon and value
            icon_frame = tk.Frame(card, bg=card_colors[i])
            icon_frame.pack(side="left", padx=15, pady=15)
            
            icon_label = tk.Label(
                icon_frame,
                text=card_texts[i].split()[0],
                font=("Arial", 24),
                bg=card_colors[i],
                fg="white"
            )
            icon_label.pack()
            
            # Text content
            text_frame = tk.Frame(card, bg=card_colors[i])
            text_frame.pack(side="left", fill="both", expand=True, padx=5, pady=15)
            
            value_label = tk.Label(
                text_frame,
                text=str(card_values[i]),
                font=("Arial", 18, "bold"),
                bg=card_colors[i],
                fg="white"
            )
            value_label.pack(anchor="w")
            
            text_label = tk.Label(
                text_frame,
                text=card_texts[i],
                font=("Arial", 10),
                bg=card_colors[i],
                fg="white"
            )
            text_label.pack(anchor="w")
        
        # Configure grid
        for i in range(3):
            stats_main.grid_columnconfigure(i, weight=1)
        for i in range(2):
            stats_main.grid_rowconfigure(i, weight=1)
        
        # Data type distribution visualization
        dtype_frame = tb.Labelframe(overview_frame, text="📊 Data Type Distribution", bootstyle="info")
        dtype_frame.pack(fill="both", expand=True, padx=10, pady=20)
        
        # Create matplotlib figure
        fig = Figure(figsize=(8, 4), dpi=80)
        ax = fig.add_subplot(111)
        
        # Prepare data for pie chart
        dtype_names = [str(dtype) for dtype in dtype_counts.index]
        dtype_values = dtype_counts.values
        
        # Create pie chart with vibrant colors (not black)
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
        wedges, texts, autotexts = ax.pie(
            dtype_values, 
            labels=dtype_names, 
            autopct='%1.1f%%',
            startangle=90,
            colors=colors[:len(dtype_names)]
        )
        ax.set_title('Data Type Distribution', fontsize=14, fontweight='bold')
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, dtype_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab 2: Column Details
        details_frame = tb.Frame(notebook)
        notebook.add(details_frame, text="🔍 Column Details")
        
        # Create treeview for column details
        col_tree_frame = tb.Frame(details_frame)
        col_tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Treeview with scrollbars
        col_tree = ttk.Treeview(
            col_tree_frame,
            columns=("Column", "Type", "Missing", "Missing %", "Unique", "Sample"),
            show="headings",
            height=15
        )
        
        # Define headings
        col_tree.heading("Column", text="Column Name")
        col_tree.heading("Type", text="Data Type")
        col_tree.heading("Missing", text="Missing Values")
        col_tree.heading("Missing %", text="Missing %")
        col_tree.heading("Unique", text="Unique Values")
        col_tree.heading("Sample", text="Sample Value")
        
        # Define column widths
        col_tree.column("Column", width=150)
        col_tree.column("Type", width=100)
        col_tree.column("Missing", width=100)
        col_tree.column("Missing %", width=80)
        col_tree.column("Unique", width=100)
        col_tree.column("Sample", width=150)
        
        # Add scrollbars
        col_scroll_y = tb.Scrollbar(col_tree_frame, orient="vertical", command=col_tree.yview)
        col_scroll_x = tb.Scrollbar(col_tree_frame, orient="horizontal", command=col_tree.xview)
        col_tree.configure(yscrollcommand=col_scroll_y.set, xscrollcommand=col_scroll_x.set)
        
        # Grid layout
        col_tree.grid(row=0, column=0, sticky="nsew")
        col_scroll_y.grid(row=0, column=1, sticky="ns")
        col_scroll_x.grid(row=1, column=0, sticky="ew")
        
        col_tree_frame.grid_rowconfigure(0, weight=1)
        col_tree_frame.grid_columnconfigure(0, weight=1)
        
        # Populate column details
        for col in self.data.columns:
            missing_count = self.data[col].isnull().sum()
            missing_pct = (missing_count / total_rows) * 100 if total_rows > 0 else 0
            unique_vals = self.data[col].nunique()
            sample = str(self.data[col].iloc[0]) if not self.data[col].empty and not pd.isna(self.data[col].iloc[0]) else "N/A"
            
            if len(sample) > 20:
                sample = sample[:17] + "..."
            
            col_tree.insert("", "end", values=(
                col,
                str(self.data[col].dtype),
                missing_count,
                f"{missing_pct:.1f}%",
                unique_vals,
                sample
            ))
        
        # Tab 3: Missing Values Analysis
        missing_frame = tb.Frame(notebook)
        notebook.add(missing_frame, text="🧹 Missing Values")
        
        if missing_values > 0:
            # Missing values visualization
            vis_frame = tb.Frame(missing_frame)
            vis_frame.pack(fill="both", expand=True, padx=10, pady=10)
            
            # Get columns with missing values
            missing_cols = self.data.columns[self.data.isnull().any()].tolist()
            missing_counts = [self.data[col].isnull().sum() for col in missing_cols]
            
            # Create bar chart with vibrant colors
            fig2 = Figure(figsize=(10, 5), dpi=80)
            ax2 = fig2.add_subplot(111)
            
            if missing_cols:
                y_pos = np.arange(len(missing_cols))
                bars = ax2.barh(y_pos, missing_counts, color='#4ECDC4')  # Teal color
                ax2.set_yticks(y_pos)
                ax2.set_yticklabels(missing_cols)
                ax2.set_xlabel('Number of Missing Values')
                ax2.set_title('Missing Values by Column', fontsize=14, fontweight='bold')
                
                # Add value labels on bars
                for bar, count in zip(bars, missing_counts):
                    width = bar.get_width()
                    ax2.text(width + max(missing_counts)*0.01, bar.get_y() + bar.get_height()/2,
                            f'{count} ({count/total_rows*100:.1f}%)',
                            va='center')
                
                fig2.tight_layout()
                
                canvas2 = FigureCanvasTkAgg(fig2, vis_frame)
                canvas2.draw()
                canvas2.get_tk_widget().pack(fill="both", expand=True)
            else:
                tb.Label(
                    vis_frame,
                    text="✅ No missing values found in the dataset!",
                    font=("Segoe UI", 16),
                    bootstyle="success"
                ).pack(expand=True, pady=50)
        else:
            tb.Label(
                missing_frame,
                text="🎉 Perfect! No missing values in the dataset.",
                font=("Segoe UI", 16),
                bootstyle="success"
            ).pack(expand=True, pady=50)
    
    def show_operations(self):
        self.clear_content()
        
        if self.data is None:
            self.show_no_data_message()
            return
        
        title = tb.Label(
            self.content_frame,
            text="🛠️ Data Operations",
            font=("Segoe UI", 20, "bold")
        )
        title.pack(pady=(20, 10))
        
        # Create notebook for operation categories
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Tab 1: Basic Cleaning
        basic_frame = tb.Frame(notebook)
        notebook.add(basic_frame, text="✨ Basic Cleaning")
        
        basic_ops = [
            ("🗑️ Remove Duplicates", self.remove_duplicates, "Remove duplicate rows from dataset", "warning"),
            ("❓ Handle Missing Values", self.handle_missing_values, "Fill or remove missing values", "info"),
            ("📝 Rename Columns", self.rename_columns, "Rename multiple columns at once", "primary"),
            ("🔧 Standardize Text", self.standardize_formats, "Clean and format text data", "success")
        ]
        
        for text, command, desc, style in basic_ops:
            op_frame = tb.Frame(basic_frame)
            op_frame.pack(fill="x", padx=30, pady=10)
            
            tb.Button(
                op_frame,
                text=text,
                command=command,
                bootstyle=style,
                width=25
            ).pack(side="left")
            
            tb.Label(
                op_frame,
                text=desc,
                font=("Segoe UI", 9),
                bootstyle="secondary"
            ).pack(side="left", padx=20)
        
        # Tab 2: Data Transformation
        transform_frame = tb.Frame(notebook)
        notebook.add(transform_frame, text="🔄 Data Transformation")
        
        transform_ops = [
            ("🔍 Filter Data", self.filter_data, "Filter rows based on conditions", "secondary"),
            ("📊 Change Data Types", self.change_data_types, "Convert columns to different data types", "info"),
            ("✂️ Remove Columns", self.remove_columns, "Remove selected columns from dataset", "danger"),
            ("📏 Normalize Data", self.normalize_data, "Scale numerical data", "success")
        ]
        
        for text, command, desc, style in transform_ops:
            op_frame = tb.Frame(transform_frame)
            op_frame.pack(fill="x", padx=30, pady=10)
            
            tb.Button(
                op_frame,
                text=text,
                command=command,
                bootstyle=style,
                width=25
            ).pack(side="left")
            
            tb.Label(
                op_frame,
                text=desc,
                font=("Segoe UI", 9),
                bootstyle="secondary"
            ).pack(side="left", padx=20)
        
        # Tab 3: Export & Save
        export_frame = tb.Frame(notebook)
        notebook.add(export_frame, text="💾 Export & Save")
        
        export_ops = [
            ("💾 Export Cleaned Data", self.export_data, "Save cleaned data to file", "success"),
            ("📋 Copy to Clipboard", self.copy_to_clipboard, "Copy data to clipboard", "primary"),
            ("🔄 Reset Changes", self.reset_to_original, "Undo all changes", "danger-outline")
        ]
        
        for text, command, desc, style in export_ops:
            op_frame = tb.Frame(export_frame)
            op_frame.pack(fill="x", padx=30, pady=10)
            
            tb.Button(
                op_frame,
                text=text,
                command=command,
                bootstyle=style,
                width=25
            ).pack(side="left")
            
            tb.Label(
                op_frame,
                text=desc,
                font=("Segoe UI", 9),
                bootstyle="secondary"
            ).pack(side="left", padx=20)
        
        # Action buttons at bottom
        action_frame = tb.Frame(self.content_frame)
        action_frame.pack(fill="x", padx=20, pady=20)
        
        tb.Button(
            action_frame,
            text="↩️ Undo Last Operation",
            command=self.undo_operation,
            bootstyle="outline",
            width=20
        ).pack(side="left", padx=10)
        
        tb.Button(
            action_frame,
            text="🔍 Preview Changes",
            command=self.show_preview,
            bootstyle="info-outline",
            width=20
        ).pack(side="left", padx=10)
        
        tb.Button(
            action_frame,
            text="📊 View Statistics",
            command=self.show_stats,
            bootstyle="success-outline",
            width=20
        ).pack(side="right", padx=10)
    
    def show_settings(self):
        self.clear_content()
        
        title = tb.Label(
            self.content_frame,
            text="⚙️ Settings & Configuration",
            font=("Segoe UI", 20, "bold")
        )
        title.pack(pady=(20, 10))
        
        # Create settings notebook
        settings_notebook = ttk.Notebook(self.content_frame)
        settings_notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Appearance tab
        appearance_frame = tb.Frame(settings_notebook)
        settings_notebook.add(appearance_frame, text="🎨 Appearance")
        
        # Theme selection
        theme_card = tb.Labelframe(appearance_frame, text="Theme Selection", bootstyle="info", padding=15)
        theme_card.pack(fill="x", pady=10, padx=10)
        
        tb.Label(
            theme_card,
            text="Choose application theme:",
            font=("Segoe UI", 11)
        ).pack(anchor="w", pady=(0, 10))
        
        # Theme buttons in grid
        theme_grid = tb.Frame(theme_card)
        theme_grid.pack(fill="x", pady=10)
        
        themes = [
            ("🌙 Darkly", "darkly", "primary"),
            ("🦸 Superhero", "superhero", "primary"),
            ("☀️ Solar", "solar", "warning"),
            ("🤖 Cyborg", "cyborg", "secondary"),
            ("💨 Vapor", "vapor", "info")
        ]
        
        for i, (name, theme_id, style) in enumerate(themes):
            btn = tb.Button(
                theme_grid,
                text=name,
                command=lambda t=theme_id: self.change_theme(t),
                bootstyle=style,
                width=15
            )
            btn.grid(row=i//3, column=i%3, padx=5, pady=5, sticky="w")
        
        # Performance tab
        perf_frame = tb.Frame(settings_notebook)
        settings_notebook.add(perf_frame, text="⚡ Performance")
        
        perf_card = tb.Labelframe(perf_frame, text="Performance Settings", bootstyle="warning", padding=15)
        perf_card.pack(fill="x", pady=10, padx=10)
        
        # Rows per page
        rows_frame = tb.Frame(perf_card)
        rows_frame.pack(fill="x", pady=10)
        
        tb.Label(rows_frame, text="Rows per page in preview:").pack(side="left", padx=5)
        self.rows_var = tk.IntVar(value=self.rows_per_page)
        rows_combo = tb.Combobox(
            rows_frame,
            textvariable=self.rows_var,
            values=[50, 100, 200, 500, 1000],
            width=10,
            state="readonly"
        )
        rows_combo.pack(side="left", padx=10)
        
        def update_rows():
            self.rows_per_page = self.rows_var.get()
            messagebox.showinfo("Settings Updated", f"Rows per page set to {self.rows_per_page}")
        
        tb.Button(
            rows_frame,
            text="Apply",
            command=update_rows,
            bootstyle="outline",
            width=8
        ).pack(side="left", padx=10)
        
        # Auto-save settings
        options_frame = tb.Frame(perf_card)
        options_frame.pack(fill="x", pady=10)
        
        self.auto_refresh_var = tk.BooleanVar(value=True)
        tb.Checkbutton(
            options_frame,
            text="Auto-refresh preview after operations",
            variable=self.auto_refresh_var,
            bootstyle="primary-round-toggle"
        ).pack(anchor="w", pady=5)
        
        self.auto_save_var = tk.BooleanVar(value=False)
        tb.Checkbutton(
            options_frame,
            text="Auto-save after each operation",
            variable=self.auto_save_var,
            bootstyle="primary-round-toggle"
        ).pack(anchor="w", pady=5)
        
        # About tab
        about_frame = tb.Frame(settings_notebook)
        settings_notebook.add(about_frame, text="ℹ️ About")
        
        about_card = tb.Labelframe(about_frame, text="About Data Cleaning Assistant", bootstyle="success", padding=20)
        about_card.pack(fill="both", expand=True, padx=10, pady=10)
        
        about_text = """Data Cleaning Assistant
Version: 2.0.0
Release Date: 2025

Features:
• Clean and preprocess data efficiently
• Handle missing values with multiple strategies
• Remove duplicates and outliers
• Transform data types
• Export to multiple formats
• Visualize data statistics

Developed for: CSM216 Python Project
Team: Data Cleaning Team

Contact: support@datacleaningpro.com"""
        
        tb.Label(
            about_card,
            text=about_text,
            font=("Consolas", 10),
            justify="left"
        ).pack(anchor="w")
        
        # Save settings button
        tb.Button(
            self.content_frame,
            text="💾 Save All Settings",
            command=self.save_settings,
            bootstyle="success",
            width=20
        ).pack(pady=20)
    
    def show_no_data_message(self):
        msg_frame = tb.Frame(self.content_frame)
        msg_frame.pack(fill="both", expand=True)
        
        tb.Label(
            msg_frame,
            text="📭 No Data Loaded",
            font=("Segoe UI", 28, "bold"),
            bootstyle="warning"
        ).pack(pady=30)
        
        tb.Label(
            msg_frame,
            text="Please upload a CSV or Excel file to get started",
            font=("Segoe UI", 14)
        ).pack(pady=10)
        
        tb.Label(
            msg_frame,
            text="Click the button below to upload your dataset",
            font=("Segoe UI", 11),
            bootstyle="secondary"
        ).pack(pady=5)
        
        tb.Button(
            msg_frame,
            text="📁 Go to File Upload",
            command=self.show_upload,
            bootstyle="primary",
            width=20
        ).pack(pady=30)
    
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def load_file(self, file_type):
        if file_type == 'csv':
            filetypes = [("CSV files", "*.csv"), ("All files", "*.*")]
            title = "Select CSV File"
        else:
            filetypes = [("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
            title = "Select Excel File"
        
        file_path = filedialog.askopenfilename(title=title, filetypes=filetypes)
        
        if file_path:
            try:
                self.status_label.config(text="● Loading...", bootstyle="warning")
                self.progress["value"] = 10
                self.root.update()
                
                # Load file
                if file_type == 'csv':
                    self.data = pd.read_csv(file_path)
                else:
                    self.data = pd.read_excel(file_path)
                
                # Store original copy
                self.original_data = self.data.copy()
                self.operation_history = []  # Reset operation history
                self.pending_changes = {}  # Clear pending changes
                
                self.progress["value"] = 100
                self.status_label.config(text="● Loaded", bootstyle="success")
                self.file_label.config(text=f"📄 {os.path.basename(file_path)}")
                
                # Update UI
                self.update_sidebar_stats()
                self.footer_label.config(
                    text=f"© 2025 Data Cleaning Assistant | Loaded: {len(self.data):,} rows, {len(self.data.columns)} columns"
                )
                
                messagebox.showinfo("Success", 
                    f"✅ File loaded successfully!\n"
                    f"Rows: {len(self.data):,}\n"
                    f"Columns: {len(self.data.columns)}\n"
                    f"Size: {self.data.memory_usage(deep=True).sum() / (1024 * 1024):.1f} MB")
                
                # Reset states
                self.current_page = 0
                self.filtered_data = None
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file:\n{str(e)}")
                self.status_label.config(text="● Error", bootstyle="danger")
                self.progress["value"] = 0
    
    def show_file_info(self, file_path):
        for widget in self.file_info_frame.winfo_children():
            widget.destroy()
        
        if self.data is not None:
            info_card = tb.Frame(self.file_info_frame, bootstyle="success")
            info_card.pack(fill="x", pady=10)
            
            tb.Label(
                info_card,
                text=f"📄 File: {os.path.basename(file_path)}",
                font=("Segoe UI", 11, "bold"),
                bootstyle="inverse-success"
            ).pack(side="left", padx=20, pady=10)
            
            tb.Label(
                info_card,
                text=f"📊 Size: {len(self.data):,} rows × {len(self.data.columns)} columns",
                font=("Segoe UI", 10),
                bootstyle="inverse-success"
            ).pack(side="left", padx=20)
            
            tb.Label(
                info_card,
                text=f"💾 Memory: {self.data.memory_usage(deep=True).sum() / (1024 * 1024):.1f} MB",
                font=("Segoe UI", 10),
                bootstyle="inverse-success"
            ).pack(side="right", padx=20)
    
    # ========== DATA PREVIEW METHODS ==========
    
    def perform_search(self, event=None):
        query = self.search_var.get().strip().lower()
        
        if not query:
            self.filtered_data = None
            self.current_page = 0
            self.display_data_page()
            return
        
        try:
            mask = pd.Series(False, index=self.data.index)
            for col in self.data.columns:
                try:
                    mask = mask | self.data[col].astype(str).str.lower().str.contains(query, na=False)
                except:
                    continue
            
            self.filtered_data = self.data[mask]
            self.current_page = 0
            self.display_data_page()
            
        except Exception as e:
            messagebox.showerror("Search Error", f"Error during search: {str(e)}")
    
    def clear_search(self):
        self.search_var.set("")
        self.filtered_data = None
        self.current_page = 0
        self.display_data_page()
    
    def change_rows_per_page(self, event=None):
        self.rows_per_page = self.rows_var.get()
        self.current_page = 0
        self.display_data_page()
    
    def display_data_page(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        display_data = self.filtered_data if self.filtered_data is not None else self.data
        
        if display_data is None or display_data.empty:
            return
        
        # Setup columns
        self.tree["column"] = list(display_data.columns)
        self.tree["show"] = "headings"
        
        for col in display_data.columns:
            self.tree.heading(col, text=col)
            col_width = min(200, max(100, len(str(col)) * 8))
            self.tree.column(col, width=col_width, minwidth=50)
        
        # Calculate pagination
        total_rows = len(display_data)
        total_pages = max(1, (total_rows + self.rows_per_page - 1) // self.rows_per_page)
        
        if self.current_page >= total_pages:
            self.current_page = total_pages - 1
        if self.current_page < 0:
            self.current_page = 0
        
        start_idx = self.current_page * self.rows_per_page
        end_idx = min(start_idx + self.rows_per_page, total_rows)
        
        # Display page
        page_data = display_data.iloc[start_idx:end_idx]
        
        start_time = time.time()
        for index, row in page_data.iterrows():
            self.tree.insert("", "end", values=list(row))
        load_time = time.time() - start_time
        
        # Update info
        if self.filtered_data is not None:
            page_info = f"🔍 Showing {len(page_data)} of {len(self.filtered_data):,} filtered rows (Page {self.current_page + 1}/{total_pages})"
        else:
            page_info = f"📊 Showing {len(page_data)} of {len(self.data):,} rows (Page {self.current_page + 1}/{total_pages})"
        
        if load_time > 0.5:
            page_info += f" | ⚡ Loaded in {load_time:.2f}s"
        
        self.page_info_label.config(text=page_info)
        self.prev_btn.config(state="normal" if self.current_page > 0 else "disabled")
        self.next_btn.config(state="normal" if self.current_page < total_pages - 1 else "disabled")
    
    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.display_data_page()
    
    def next_page(self):
        display_data = self.filtered_data if self.filtered_data is not None else self.data
        if display_data is None:
            return
        
        total_pages = max(1, (len(display_data) + self.rows_per_page - 1) // self.rows_per_page)
        
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.display_data_page()
    
    # ========== Operations with Apply Changes buttons ==========
    
    def remove_duplicates(self):
        if self.data is None:
            return
        
        dialog = tb.Toplevel(self.root)
        dialog.title("Remove Duplicates")
        dialog.geometry("500x300")
        dialog.transient(self.root)
        
        tb.Label(
            dialog,
            text="🗑️ Remove Duplicate Rows",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=20)
        
        # Information
        info_frame = tb.Frame(dialog)
        info_frame.pack(pady=10, padx=30, fill="x")
        
        original_count = len(self.data)
        duplicate_count = self.data.duplicated().sum()
        
        tb.Label(
            info_frame,
            text=f"Current rows: {original_count:,}\nDuplicate rows found: {duplicate_count:,}",
            font=("Segoe UI", 11)
        ).pack(pady=10)
        
        if duplicate_count == 0:
            tb.Label(
                info_frame,
                text="✅ No duplicate rows found!",
                font=("Segoe UI", 11, "bold"),
                bootstyle="success"
            ).pack(pady=10)
        
        def apply_remove_duplicates():
            if duplicate_count > 0:
                original_count = len(self.data)
                self.data = self.data.drop_duplicates()
                new_count = len(self.data)
                removed = original_count - new_count
                
                # Add to operation history
                self.operation_history.append({
                    'type': 'remove_duplicates',
                    'original_count': original_count,
                    'new_count': new_count,
                    'removed': removed
                })
                
                messagebox.showinfo("Success", f"✅ Removed {removed} duplicate rows!")
                self.update_status(f"Removed {removed} duplicates")
                self.update_sidebar_stats()
                self.refresh_preview()
            else:
                messagebox.showinfo("No Duplicates", "No duplicate rows to remove.")
            
            dialog.destroy()
        
        # Apply Changes Button
        apply_button = tb.Button(
            dialog,
            text="✅ Apply Changes",
            command=apply_remove_duplicates,
            bootstyle="success",
            width=20
        )
        apply_button.pack(pady=20)
        
        # Cancel button
        tb.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="outline",
            width=20
        ).pack(pady=5)
    
    def handle_missing_values(self):
        if self.data is None:
            return
        
        dialog = tb.Toplevel(self.root)
        dialog.title("Handle Missing Values")
        dialog.geometry("500x500")
        dialog.transient(self.root)
        
        tb.Label(
            dialog,
            text="❓ Handle Missing Values",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=15)
        
        # Missing values summary
        summary_frame = tb.Frame(dialog)
        summary_frame.pack(fill="x", padx=30, pady=10)
        
        missing_before = self.data.isnull().sum().sum()
        tb.Label(
            summary_frame,
            text=f"Missing values found: {missing_before:,}",
            font=("Segoe UI", 11)
        ).pack(pady=5)
        
        if missing_before == 0:
            tb.Label(
                summary_frame,
                text="✅ No missing values found!",
                font=("Segoe UI", 11, "bold"),
                bootstyle="success"
            ).pack(pady=10)
        
        strategy_var = tk.StringVar(value="mean")
        
        strategies = [
            ("📊 Fill numeric with Mean", "mean"),
            ("📈 Fill numeric with Median", "median"),
            ("🔢 Fill with Mode (most common)", "mode"),
            ("✏️ Fill with Custom Value", "custom"),
            ("🗑️ Remove rows with missing values", "drop_rows"),
            ("✂️ Remove columns with missing values", "drop_cols")
        ]
        
        for text, value in strategies:
            tb.Radiobutton(
                dialog,
                text=text,
                variable=strategy_var,
                value=value,
                bootstyle="primary"
            ).pack(anchor="w", padx=40, pady=5)
        
        custom_frame = tb.Frame(dialog)
        custom_frame.pack(pady=15, fill="x", padx=40)
        
        tb.Label(custom_frame, text="Custom value:").pack(side="left")
        custom_entry = tb.Entry(custom_frame, width=20)
        custom_entry.pack(side="left", padx=10)
        
        def apply_strategy():
            strategy = strategy_var.get()
            custom_value = custom_entry.get()
            missing_before = self.data.isnull().sum().sum()
            
            try:
                if strategy == "drop_rows":
                    self.data = self.data.dropna()
                    action = "rows removed"
                elif strategy == "drop_cols":
                    self.data = self.data.dropna(axis=1)
                    action = "columns removed"
                elif strategy == "mean":
                    numeric_cols = self.data.select_dtypes(include=[np.number]).columns
                    self.data[numeric_cols] = self.data[numeric_cols].fillna(self.data[numeric_cols].mean())
                    action = "filled with mean"
                elif strategy == "median":
                    numeric_cols = self.data.select_dtypes(include=[np.number]).columns
                    self.data[numeric_cols] = self.data[numeric_cols].fillna(self.data[numeric_cols].median())
                    action = "filled with median"
                elif strategy == "mode":
                    for col in self.data.columns:
                        mode_val = self.data[col].mode()
                        if not mode_val.empty:
                            self.data[col] = self.data[col].fillna(mode_val[0])
                    action = "filled with mode"
                elif strategy == "custom" and custom_value:
                    self.data = self.data.fillna(custom_value)
                    action = f"filled with '{custom_value}'"
                else:
                    messagebox.showwarning("Invalid", "Please select a valid strategy")
                    return
                
                missing_after = self.data.isnull().sum().sum()
                handled = missing_before - missing_after
                
                # Add to operation history
                self.operation_history.append({
                    'type': 'handle_missing',
                    'strategy': strategy,
                    'missing_before': missing_before,
                    'missing_after': missing_after,
                    'handled': handled
                })
                
                messagebox.showinfo(
                    "Success",
                    f"✅ Handled {handled} missing values!\n"
                    f"Strategy: {action}\n"
                    f"Remaining missing: {missing_after}"
                )
                
                self.update_status(f"Handled {handled} missing values")
                self.update_sidebar_stats()
                dialog.destroy()
                self.refresh_preview()
                
            except Exception as e:
                messagebox.showerror("Error", f"Operation failed:\n{str(e)}")
        
        # Apply Changes Button
        apply_button = tb.Button(
            dialog,
            text="✅ Apply Changes",
            command=apply_strategy,
            bootstyle="success",
            width=20
        )
        apply_button.pack(pady=20)
        
        # Cancel button
        tb.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="outline",
            width=20
        ).pack(pady=5)
    
    def rename_columns(self):
        if self.data is None:
            return
        
        dialog = tb.Toplevel(self.root)
        dialog.title("Rename Columns")
        dialog.geometry("600x550")
        dialog.transient(self.root)
        
        tb.Label(
            dialog,
            text="📝 Rename Columns",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=15)
        
        # Instruction
        tb.Label(
            dialog,
            text="Edit column names (one per line):",
            font=("Segoe UI", 10)
        ).pack(pady=5)
        
        # Create text widget with scrollbars
        text_frame = tb.Frame(dialog)
        text_frame.pack(fill="both", expand=True, padx=30, pady=10)
        
        # Add scrollbars
        v_scroll = tb.Scrollbar(text_frame)
        v_scroll.pack(side="right", fill="y")
        
        h_scroll = tb.Scrollbar(text_frame, orient="horizontal")
        h_scroll.pack(side="bottom", fill="x")
        
        edit_text = tk.Text(text_frame, height=15, width=60, 
                          yscrollcommand=v_scroll.set, 
                          xscrollcommand=h_scroll.set,
                          font=("Consolas", 10))
        edit_text.pack(side="left", fill="both", expand=True)
        
        v_scroll.config(command=edit_text.yview)
        h_scroll.config(command=edit_text.xview)
        
        # Populate with current column names
        current_columns = list(self.data.columns)
        edit_text.insert("1.0", "\n".join(current_columns))
        
        def apply_renaming():
            new_names = edit_text.get("1.0", "end-1c").strip().split('\n')
            
            if len(new_names) != len(self.data.columns):
                messagebox.showwarning(
                    "Count Mismatch",
                    f"Expected {len(self.data.columns)} names, got {len(new_names)}"
                )
                return
            
            # Save old column names for undo functionality
            old_columns = list(self.data.columns)
            
            rename_dict = {}
            changes = 0
            for old, new in zip(self.data.columns, new_names):
                new = new.strip()
                if old != new and new:
                    rename_dict[old] = new
                    changes += 1
            
            if rename_dict:
                # Apply renaming
                self.data.rename(columns=rename_dict, inplace=True)
                
                # Add to operation history for undo
                self.operation_history.append({
                    'type': 'rename_columns',
                    'old_columns': old_columns,
                    'new_columns': list(self.data.columns),
                    'changes': changes
                })
                
                messagebox.showinfo("Success", f"✅ Renamed {changes} columns!")
                self.update_status(f"Renamed {changes} columns")
                self.update_sidebar_stats()
                dialog.destroy()
                self.refresh_preview()
            else:
                messagebox.showinfo("No Changes", "No columns were renamed.")
                dialog.destroy()
        
        # Apply Changes Button
        apply_button = tb.Button(
            dialog,
            text="✅ Apply Changes",
            command=apply_renaming,
            bootstyle="success",
            width=20
        )
        apply_button.pack(pady=10)
        
        # Cancel button
        tb.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="outline",
            width=20
        ).pack(pady=5)
    
    def standardize_formats(self):
        if self.data is None:
            return
        
        dialog = tb.Toplevel(self.root)
        dialog.title("Standardize Text Formats")
        dialog.geometry("500x300")
        dialog.transient(self.root)
        
        tb.Label(
            dialog,
            text="🔧 Standardize Text Formats",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=20)
        
        # Information
        info_frame = tb.Frame(dialog)
        info_frame.pack(pady=10, padx=30, fill="x")
        
        text_cols = self.data.select_dtypes(include=['object']).columns
        count = len(text_cols)
        
        tb.Label(
            info_frame,
            text=f"Text columns found: {count}\n\nOperation will:\n• Trim whitespace\n• Convert to Title Case",
            font=("Segoe UI", 11),
            justify="left"
        ).pack(pady=10)
        
        if count == 0:
            tb.Label(
                info_frame,
                text="⚠️ No text columns found!",
                font=("Segoe UI", 11, "bold"),
                bootstyle="warning"
            ).pack(pady=10)
        
        def apply_standardization():
            if count > 0:
                text_cols = self.data.select_dtypes(include=['object']).columns
                count = 0
                
                for col in text_cols:
                    self.data[col] = self.data[col].astype(str).str.strip().str.title()
                    count += 1
                
                # Add to operation history
                self.operation_history.append({
                    'type': 'standardize_formats',
                    'columns_standardized': list(text_cols),
                    'count': count
                })
                
                messagebox.showinfo("Success", f"✅ Standardized {count} text columns!")
                self.update_status(f"Standardized {count} columns")
                self.refresh_preview()
            else:
                messagebox.showinfo("No Text Columns", "No text columns to standardize.")
            
            dialog.destroy()
        
        # Apply Changes Button
        apply_button = tb.Button(
            dialog,
            text="✅ Apply Changes",
            command=apply_standardization,
            bootstyle="success",
            width=20
        )
        apply_button.pack(pady=20)
        
        # Cancel button
        tb.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="outline",
            width=20
        ).pack(pady=5)
    
    def filter_data(self):
        if self.data is None:
            return
        
        dialog = tb.Toplevel(self.root)
        dialog.title("Filter Data")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        
        tb.Label(
            dialog,
            text="🔍 Filter Data",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=15)
        
        # Column selection
        col_frame = tb.Frame(dialog)
        col_frame.pack(fill="x", padx=40, pady=10)
        
        tb.Label(col_frame, text="Column:").pack(side="left")
        col_var = tk.StringVar()
        col_combo = tb.Combobox(col_frame, textvariable=col_var, values=list(self.data.columns), state="readonly", width=25)
        col_combo.pack(side="left", padx=10)
        col_combo.current(0)
        
        # Operator selection
        op_frame = tb.Frame(dialog)
        op_frame.pack(fill="x", padx=40, pady=10)
        
        tb.Label(op_frame, text="Condition:").pack(side="left")
        op_var = tk.StringVar(value="equals")
        op_combo = tb.Combobox(op_frame, textvariable=op_var, 
                              values=["equals", "contains", "greater than", "less than", "starts with", "ends with"],
                              state="readonly", width=20)
        op_combo.pack(side="left", padx=10)
        
        # Value entry
        val_frame = tb.Frame(dialog)
        val_frame.pack(fill="x", padx=40, pady=10)
        
        tb.Label(val_frame, text="Value:").pack(side="left")
        val_entry = tb.Entry(val_frame, width=25)
        val_entry.pack(side="left", padx=10)
        
        def apply_filter():
            col = col_var.get()
            condition = op_var.get()
            value = val_entry.get()
            
            if not col or not value:
                messagebox.showwarning("Missing", "Please fill all fields")
                return
            
            original_count = len(self.data)
            
            try:
                if condition == "equals":
                    self.data = self.data[self.data[col].astype(str) == value]
                elif condition == "contains":
                    self.data = self.data[self.data[col].astype(str).str.contains(value, case=False, na=False)]
                elif condition == "greater than":
                    self.data = self.data[self.data[col] > float(value)]
                elif condition == "less than":
                    self.data = self.data[self.data[col] < float(value)]
                elif condition == "starts with":
                    self.data = self.data[self.data[col].astype(str).str.startswith(value, na=False)]
                elif condition == "ends with":
                    self.data = self.data[self.data[col].astype(str).str.endswith(value, na=False)]
                
                new_count = len(self.data)
                removed = original_count - new_count
                
                # Add to operation history
                self.operation_history.append({
                    'type': 'filter_data',
                    'column': col,
                    'condition': condition,
                    'value': value,
                    'original_count': original_count,
                    'new_count': new_count,
                    'removed': removed
                })
                
                messagebox.showinfo(
                    "Success",
                    f"✅ Filter applied!\n"
                    f"Before: {original_count} rows\n"
                    f"After: {new_count} rows\n"
                    f"Removed: {removed} rows"
                )
                
                self.update_status(f"Filtered to {new_count} rows")
                self.update_sidebar_stats()
                dialog.destroy()
                
                self.current_page = 0
                self.filtered_data = None
                self.refresh_preview()
                
            except Exception as e:
                messagebox.showerror("Error", f"Filter error:\n{str(e)}")
        
        # Apply Changes Button
        apply_button = tb.Button(
            dialog,
            text="✅ Apply Changes",
            command=apply_filter,
            bootstyle="success",
            width=20
        )
        apply_button.pack(pady=20)
        
        # Cancel button
        tb.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="outline",
            width=20
        ).pack(pady=5)
    
    def change_data_types(self):
        if self.data is None:
            return
        
        dialog = tb.Toplevel(self.root)
        dialog.title("Change Data Types")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        
        tb.Label(
            dialog,
            text="📊 Change Data Types",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=15)
        
        # Create listbox with scrollbar
        list_frame = tb.Frame(dialog)
        list_frame.pack(fill="both", expand=True, padx=40, pady=10)
        
        scrollbar = tb.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        listbox = tk.Listbox(list_frame, selectmode="multiple", yscrollcommand=scrollbar.set, height=12)
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=listbox.yview)
        
        for col in self.data.columns:
            listbox.insert("end", f"{col} ({self.data[col].dtype})")
        
        # Data type selection
        type_frame = tb.Frame(dialog)
        type_frame.pack(fill="x", padx=40, pady=15)
        
        tb.Label(type_frame, text="Convert to:").pack(side="left", padx=5)
        type_var = tk.StringVar(value="string")
        type_combo = tb.Combobox(type_frame, textvariable=type_var, 
                                values=["string", "integer", "float", "datetime", "boolean", "category"],
                                state="readonly", width=15)
        type_combo.pack(side="left", padx=10)
        
        def apply_type_change():
            selected = listbox.curselection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select at least one column")
                return
            
            new_type = type_var.get()
            changed = 0
            changed_columns = []
            
            for idx in selected:
                col_name = listbox.get(idx).split(" (")[0]
                try:
                    old_dtype = str(self.data[col_name].dtype)
                    if new_type == "string":
                        self.data[col_name] = self.data[col_name].astype(str)
                    elif new_type == "integer":
                        self.data[col_name] = pd.to_numeric(self.data[col_name], errors='coerce').astype('Int64')
                    elif new_type == "float":
                        self.data[col_name] = pd.to_numeric(self.data[col_name], errors='coerce').astype(float)
                    elif new_type == "datetime":
                        self.data[col_name] = pd.to_datetime(self.data[col_name], errors='coerce')
                    elif new_type == "boolean":
                        self.data[col_name] = self.data[col_name].astype(bool)
                    elif new_type == "category":
                        self.data[col_name] = self.data[col_name].astype('category')
                    
                    changed_columns.append({
                        'name': col_name,
                        'old_dtype': old_dtype,
                        'new_dtype': new_type
                    })
                    changed += 1
                except Exception as e:
                    messagebox.showwarning("Conversion Error", f"Could not convert {col_name}: {str(e)}")
            
            # Add to operation history
            if changed > 0:
                self.operation_history.append({
                    'type': 'change_data_types',
                    'changed_columns': changed_columns,
                    'count': changed
                })
            
            messagebox.showinfo("Success", f"✅ Changed data type for {changed} columns to {new_type}")
            self.update_status(f"Changed types for {changed} columns")
            dialog.destroy()
            self.refresh_preview()
        
        # Apply Changes Button
        apply_button = tb.Button(
            dialog,
            text="✅ Apply Changes",
            command=apply_type_change,
            bootstyle="success",
            width=20
        )
        apply_button.pack(pady=20)
        
        # Cancel button
        tb.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="outline",
            width=20
        ).pack(pady=5)
    
    def remove_columns(self):
        if self.data is None:
            return
        
        dialog = tb.Toplevel(self.root)
        dialog.title("Remove Columns")
        dialog.geometry("500x450")
        dialog.transient(self.root)
        
        tb.Label(
            dialog,
            text="✂️ Remove Columns",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=15)
        
        tb.Label(
            dialog,
            text="Select columns to remove:",
            font=("Segoe UI", 10)
        ).pack(pady=5)
        
        list_frame = tb.Frame(dialog)
        list_frame.pack(fill="both", expand=True, padx=40, pady=10)
        
        scrollbar = tb.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        listbox = tk.Listbox(list_frame, selectmode="multiple", yscrollcommand=scrollbar.set, height=12)
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=listbox.yview)
        
        for col in self.data.columns:
            listbox.insert("end", col)
        
        def apply_remove_columns():
            selected = listbox.curselection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select at least one column")
                return
            
            columns_to_remove = [listbox.get(idx) for idx in selected]
            
            if messagebox.askyesno("Confirm", f"Remove {len(columns_to_remove)} columns?"):
                # Add to operation history
                self.operation_history.append({
                    'type': 'remove_columns',
                    'removed_columns': columns_to_remove,
                    'count': len(columns_to_remove)
                })
                
                self.data = self.data.drop(columns=columns_to_remove)
                messagebox.showinfo("Success", f"✅ Removed {len(columns_to_remove)} columns!")
                self.update_status(f"Removed {len(columns_to_remove)} columns")
                self.update_sidebar_stats()
                dialog.destroy()
                self.refresh_preview()
        
        # Apply Changes Button
        apply_button = tb.Button(
            dialog,
            text="✅ Apply Changes",
            command=apply_remove_columns,
            bootstyle="danger",
            width=20
        )
        apply_button.pack(pady=20)
        
        # Cancel button
        tb.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="outline",
            width=20
        ).pack(pady=5)
    
    def normalize_data(self):
        if self.data is None:
            return
        
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            messagebox.showinfo("No Numeric Columns", "No numeric columns found to normalize.")
            return
        
        dialog = tb.Toplevel(self.root)
        dialog.title("Normalize Data")
        dialog.geometry("500x450")
        dialog.transient(self.root)
        
        tb.Label(
            dialog,
            text="📏 Normalize Data",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=15)
        
        tb.Label(
            dialog,
            text="Select columns to normalize (Min-Max scaling):",
            font=("Segoe UI", 10)
        ).pack(pady=5)
        
        list_frame = tb.Frame(dialog)
        list_frame.pack(fill="both", expand=True, padx=40, pady=10)
        
        scrollbar = tb.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        listbox = tk.Listbox(list_frame, selectmode="multiple", yscrollcommand=scrollbar.set, height=10)
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=listbox.yview)
        
        for col in numeric_cols:
            listbox.insert("end", col)
        
        # Select all by default
        for i in range(len(numeric_cols)):
            listbox.selection_set(i)
        
        def apply_normalization():
            selected = listbox.curselection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select at least one column")
                return
            
            cols_to_normalize = [listbox.get(idx) for idx in selected]
            normalized_info = []
            
            try:
                for col in cols_to_normalize:
                    # Save original min and max for undo
                    original_min = self.data[col].min()
                    original_max = self.data[col].max()
                    
                    # Min-Max normalization
                    min_val = self.data[col].min()
                    max_val = self.data[col].max()
                    if max_val > min_val:  # Avoid division by zero
                        self.data[col] = (self.data[col] - min_val) / (max_val - min_val)
                    
                    normalized_info.append({
                        'column': col,
                        'original_min': original_min,
                        'original_max': original_max,
                        'normalized_min': self.data[col].min(),
                        'normalized_max': self.data[col].max()
                    })
                
                # Add to operation history
                self.operation_history.append({
                    'type': 'normalize_data',
                    'normalized_columns': normalized_info,
                    'count': len(cols_to_normalize)
                })
                
                messagebox.showinfo("Success", f"✅ Normalized {len(cols_to_normalize)} columns!")
                self.update_status(f"Normalized {len(cols_to_normalize)} columns")
                dialog.destroy()
                self.refresh_preview()
                
            except Exception as e:
                messagebox.showerror("Error", f"Normalization failed:\n{str(e)}")
        
        # Apply Changes Button
        apply_button = tb.Button(
            dialog,
            text="✅ Apply Changes",
            command=apply_normalization,
            bootstyle="success",
            width=20
        )
        apply_button.pack(pady=20)
        
        # Cancel button
        tb.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            bootstyle="outline",
            width=20
        ).pack(pady=5)
    
    def export_data(self):
        if self.data is None:
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx"),
                ("JSON files", "*.json"),
                ("All files", "*.*")
            ],
            title="Save Cleaned Data"
        )
        
        if file_path:
            try:
                if file_path.endswith('.csv'):
                    self.data.to_csv(file_path, index=False)
                    format_name = "CSV"
                elif file_path.endswith('.xlsx'):
                    self.data.to_excel(file_path, index=False)
                    format_name = "Excel"
                elif file_path.endswith('.json'):
                    self.data.to_json(file_path, orient='records')
                    format_name = "JSON"
                else:
                    self.data.to_csv(file_path, index=False)
                    format_name = "CSV"
                
                messagebox.showinfo(
                    "Success",
                    f"✅ Data exported successfully!\n"
                    f"Format: {format_name}\n"
                    f"Location: {file_path}\n"
                    f"Size: {len(self.data)} rows × {len(self.data.columns)} columns"
                )
                self.update_status("Data exported")
                
            except Exception as e:
                messagebox.showerror("Error", f"Export failed:\n{str(e)}")
    
    def copy_to_clipboard(self):
        if self.data is None:
            return
        
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.data.to_string())
            messagebox.showinfo("Success", "✅ Data copied to clipboard!")
            self.update_status("Copied to clipboard")
        except:
            messagebox.showerror("Error", "Failed to copy to clipboard")
    
    def undo_operation(self):
        if self.operation_history:
            last_op = self.operation_history.pop()
            
            if last_op['type'] == 'rename_columns':
                # Restore old column names
                old_columns = last_op['old_columns']
                self.data.columns = old_columns
                messagebox.showinfo("Undo", "✅ Column renaming undone!")
                self.update_status("Undid column renaming")
                self.update_sidebar_stats()
                self.refresh_preview()
            
            elif last_op['type'] == 'remove_duplicates':
                # Note: Cannot fully undo remove duplicates without original data
                messagebox.showinfo("Undo", "Cannot undo duplicate removal. Use 'Reset to Original' instead.")
            
            elif last_op['type'] == 'handle_missing':
                messagebox.showinfo("Undo", "Cannot undo missing value handling. Use 'Reset to Original' instead.")
            
            elif last_op['type'] == 'filter_data':
                messagebox.showinfo("Undo", "Cannot undo filtering. Use 'Reset to Original' instead.")
            
            elif last_op['type'] == 'remove_columns':
                messagebox.showinfo("Undo", "Cannot undo column removal. Use 'Reset to Original' instead.")
            
            elif last_op['type'] == 'change_data_types' or last_op['type'] == 'standardize_formats' or last_op['type'] == 'normalize_data':
                messagebox.showinfo("Undo", "Cannot undo data transformation. Use 'Reset to Original' instead.")
            
        elif self.original_data is not None:
            if messagebox.askyesno("Undo", "Reset all changes to original data?"):
                self.data = self.original_data.copy()
                self.operation_history = []
                self.pending_changes.clear()
                messagebox.showinfo("Success", "✅ All changes undone!")
                self.update_status("Reset to original")
                self.update_sidebar_stats()
                self.refresh_preview()
        else:
            messagebox.showinfo("No Original", "No original data available.")
    
    def reset_to_original(self):
        self.undo_operation()
    
    def save_settings(self):
        messagebox.showinfo("Settings Saved", "✅ Settings have been saved successfully!")
        self.update_status("Settings saved")
    
    def refresh_preview(self):
        if hasattr(self, 'tree') and self.tree.winfo_exists():
            self.current_page = 0
            self.filtered_data = None
            self.display_data_page()
    
    def update_status(self, message):
        self.status_label.config(text=f"● {message}", bootstyle="success")
        self.footer_label.config(text=f"© 2025 Data Cleaning Assistant | {message}")
    
    def toggle_theme(self):
        themes = ["darkly", "superhero", "solar", "cyborg", "vapor"]
        current_index = themes.index(self.current_theme) if self.current_theme in themes else 0
        next_theme = themes[(current_index + 1) % len(themes)]
        self.change_theme(next_theme)
    
    def change_theme(self, theme):
        try:
            self.style.theme_use(theme)
            self.current_theme = theme
            self.theme_btn.config(text=f"🎨 {theme.capitalize()}")
            self.update_status(f"Theme changed to {theme}")
        except:
            self.style.theme_use("darkly")
            self.current_theme = "darkly"
    
    # ========== DEBUG FUNCTION ==========
    
    def debug_show_changes(self):
        """Debug function to show current changes - FOR DEMONSTRATION"""
        if self.data is None:
            messagebox.showinfo("Debug", "No data loaded")
            return
        
        # Create debug dialog
        debug_dialog = tb.Toplevel(self.root)
        debug_dialog.title("🐛 Debug Information - Changes Report")
        debug_dialog.geometry("900x700")
        debug_dialog.transient(self.root)
        
        # Title
        tb.Label(
            debug_dialog,
            text="🐛 Debug Information - Changes Report",
            font=("Segoe UI", 14, "bold"),
            bootstyle="warning"
        ).pack(pady=15)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(debug_dialog)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Tab 1: Current Data State
        current_tab = tb.Frame(notebook)
        notebook.add(current_tab, text="📊 Current Data")
        
        # Create text widget with scrollbar
        text_frame = tb.Frame(current_tab)
        text_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = tb.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")
        
        debug_text = tk.Text(text_frame, wrap="word", yscrollcommand=scrollbar.set, 
                           font=("Consolas", 10), bg="#2c3e50", fg="white")
        debug_text.pack(fill="both", expand=True)
        scrollbar.config(command=debug_text.yview)
        
        # Add debug information
        debug_info = "="*70 + "\n"
        debug_info += "CURRENT DATA STATE\n"
        debug_info += "="*70 + "\n\n"
        
        # Basic info
        debug_info += "📊 BASIC DATA INFORMATION:\n"
        debug_info += "-"*40 + "\n"
        debug_info += f"Rows: {len(self.data):,}\n"
        debug_info += f"Columns: {len(self.data.columns)}\n"
        debug_info += f"Memory Usage: {self.data.memory_usage(deep=True).sum() / (1024 * 1024):.2f} MB\n"
        debug_info += f"Missing Values: {self.data.isnull().sum().sum():,}\n"
        debug_info += f"Duplicate Rows: {self.data.duplicated().sum():,}\n\n"
        
        # Column information
        debug_info += "📋 CURRENT COLUMN NAMES:\n"
        debug_info += "-"*40 + "\n"
        for i, col in enumerate(self.data.columns, 1):
            debug_info += f"{i:2}. {col} ({self.data[col].dtype})\n"
        
        debug_info += "\n" + "="*70 + "\n"
        
        # Insert text and make read-only
        debug_text.insert("1.0", debug_info)
        debug_text.config(state="disabled")
        
        # Tab 2: Operation History
        history_tab = tb.Frame(notebook)
        notebook.add(history_tab, text="🔄 Operation History")
        
        # Create text widget for history
        history_frame = tb.Frame(history_tab)
        history_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        history_scrollbar = tb.Scrollbar(history_frame)
        history_scrollbar.pack(side="right", fill="y")
        
        history_text = tk.Text(history_frame, wrap="word", yscrollcommand=history_scrollbar.set,
                             font=("Consolas", 10), bg="#2c3e50", fg="white")
        history_text.pack(fill="both", expand=True)
        history_scrollbar.config(command=history_text.yview)
        
        # Add history information
        history_info = "="*70 + "\n"
        history_info += "OPERATION HISTORY\n"
        history_info += "="*70 + "\n\n"
        
        if self.operation_history:
            for i, op in enumerate(self.operation_history, 1):
                history_info += f"Operation #{i}: {op['type'].replace('_', ' ').title()}\n"
                history_info += "-"*30 + "\n"
                
                if op['type'] == 'rename_columns':
                    history_info += f"   Changed {op.get('changes', 0)} column names\n"
                    if 'old_columns' in op and 'new_columns' in op:
                        for old, new in zip(op['old_columns'], op['new_columns']):
                            if old != new:
                                history_info += f"     '{old}' → '{new}'\n"
                
                elif op['type'] == 'remove_duplicates':
                    history_info += f"   Removed {op.get('removed', 0)} duplicate rows\n"
                    history_info += f"   Rows before: {op.get('original_count', 0)}\n"
                    history_info += f"   Rows after: {op.get('new_count', 0)}\n"
                
                elif op['type'] == 'handle_missing':
                    history_info += f"   Handled {op.get('handled', 0)} missing values\n"
                    history_info += f"   Strategy: {op.get('strategy', 'unknown')}\n"
                    history_info += f"   Missing before: {op.get('missing_before', 0)}\n"
                    history_info += f"   Missing after: {op.get('missing_after', 0)}\n"
                
                elif op['type'] == 'remove_columns':
                    history_info += f"   Removed {op.get('count', 0)} columns:\n"
                    for col in op.get('removed_columns', []):
                        history_info += f"     - {col}\n"
                
                elif op['type'] == 'filter_data':
                    history_info += f"   Filtered data on column: {op.get('column', 'unknown')}\n"
                    history_info += f"   Condition: {op.get('condition', 'unknown')}\n"
                    history_info += f"   Value: {op.get('value', 'unknown')}\n"
                    history_info += f"   Rows before: {op.get('original_count', 0)}\n"
                    history_info += f"   Rows after: {op.get('new_count', 0)}\n"
                    history_info += f"   Removed: {op.get('removed', 0)} rows\n"
                
                elif op['type'] == 'change_data_types':
                    history_info += f"   Changed {op.get('count', 0)} columns:\n"
                    for col_info in op.get('changed_columns', []):
                        history_info += f"     - {col_info['name']}: {col_info['old_dtype']} → {col_info['new_dtype']}\n"
                
                elif op['type'] == 'standardize_formats':
                    history_info += f"   Standardized {op.get('count', 0)} text columns\n"
                
                elif op['type'] == 'normalize_data':
                    history_info += f"   Normalized {op.get('count', 0)} columns\n"
                
                history_info += "\n"
        else:
            history_info += "No operations performed yet.\n"
        
        history_info += "="*70 + "\n"
        
        # Insert history text and make read-only
        history_text.insert("1.0", history_info)
        history_text.config(state="disabled")
        
        # Close button
        tb.Button(
            debug_dialog,
            text="Close Debug",
            command=debug_dialog.destroy,
            bootstyle="warning",
            width=15
        ).pack(pady=10)

def main():
    root = tb.Window(themename="darkly")
    app = DataCleaningApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()