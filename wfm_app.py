import os
import re
import math
import pandas as pd
import numpy as np
import threading
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import filedialog, messagebox
from datetime import datetime, timedelta

# Testing new layout split

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class WFMApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("WFM SLA Outlook - Advanced Engine")
        self.geometry("1450x900")
        self.withdraw()  # Hides the window while it builds
        
        # --- 1. GLOBAL UI SETTINGS ---
        self.grid_columnconfigure(0, weight=0, minsize=260) # Bumped to 260 for safety
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.configure(fg_color="#F4F6F9") 
        main_font = ctk.CTkFont(family="Segoe UI", size=13)
        bold_font = ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        h1_font = ctk.CTkFont(family="Segoe UI", size=22, weight="bold")

        # --- 2. SIDEBAR REDESIGN (Dark Mode) ---
        self.sidebar_frame = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color="#1E1E2F")
        self.sidebar_frame.grid(row=0, column=0, sticky="ns")
        self.sidebar_frame.grid_propagate(False)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="WFM Studio", font=h1_font, text_color="#FFFFFF")
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 30), sticky="w")
        
        # --- Data Hub Section ---
        ctk.CTkLabel(self.sidebar_frame, text="DATA HUB", font=ctk.CTkFont(size=11, weight="bold"), text_color="#8B8B9E").grid(row=1, column=0, padx=20, pady=(0, 5), sticky="w")
        
        self.btn_fct = ctk.CTkButton(self.sidebar_frame, text="📁 Upload Forecast", command=self.load_fct, fg_color="#2A2A3C", hover_color="#3A3A5A", text_color="#FFFFFF", anchor="w")
        self.btn_fct.grid(row=2, column=0, padx=15, pady=(0, 5), sticky="ew") 
        
        self.fct_path = ctk.StringVar()
        self.fct_status = ctk.StringVar(value="❌ No forecast")
        self.lbl_fct = ctk.CTkLabel(self.sidebar_frame, textvariable=self.fct_status, font=ctk.CTkFont(size=11), text_color="#A0A0B5")
        self.lbl_fct.grid(row=3, column=0, padx=20, pady=(0, 15), sticky="w")

        self.btn_sch = ctk.CTkButton(self.sidebar_frame, text="📁 Upload Schedules", command=self.load_sch, fg_color="#2A2A3C", hover_color="#3A3A5A", text_color="#FFFFFF", anchor="w")
        self.btn_sch.grid(row=4, column=0, padx=15, pady=(0, 5), sticky="ew")
        
        self.sch_status = ctk.StringVar(value="❌ No schedules")
        self.lbl_sch = ctk.CTkLabel(self.sidebar_frame, textvariable=self.sch_status, font=ctk.CTkFont(size=11), text_color="#A0A0B5")
        self.lbl_sch.grid(row=5, column=0, padx=20, pady=(0, 10), sticky="w")

        # --- Spacer to push config down ---
        self.sidebar_frame.grid_rowconfigure(6, weight=1) 
        ctk.CTkFrame(self.sidebar_frame, fg_color="transparent").grid(row=6, column=0)

        # --- Configuration Section ---
        ctk.CTkLabel(self.sidebar_frame, text="SIMULATION CONFIG", font=ctk.CTkFont(size=11, weight="bold"), text_color="#8B8B9E").grid(row=7, column=0, padx=20, pady=(0, 5), sticky="w")
        
        ctk.CTkLabel(self.sidebar_frame, text="Target Markets:", font=main_font, text_color="#FFFFFF").grid(row=8, column=0, padx=20, sticky="w")
        
        # 100% clean check box frame, no phantom duplicates
        self.market_checkboxes = {}
        mkt_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        mkt_frame.grid(row=9, column=0, padx=15, pady=(0, 10), sticky="ew")
        mkt_frame.grid_columnconfigure((0, 1), weight=1)
        
        for i, m in enumerate(["FR", "UK", "ES", "IT"]):
            var = ctk.BooleanVar(master=self, value=True) 
            chk = ctk.CTkCheckBox(mkt_frame, text=m, variable=var, text_color="#FFFFFF")
            chk.grid(row=i//2, column=i%2, padx=5, pady=5, sticky="w")
            self.market_checkboxes[m] = var

        ctk.CTkLabel(self.sidebar_frame, text="Date Range:", font=main_font, text_color="#FFFFFF").grid(row=10, column=0, padx=20, sticky="w")
        date_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        date_frame.grid(row=11, column=0, padx=15, pady=(0, 10), sticky="ew")
        date_frame.grid_columnconfigure(0, weight=1)
        
        self.opt_date_start = ctk.CTkOptionMenu(date_frame, values=["Start Date"], command=self.on_main_start_change, fg_color="#2A2A3C", button_color="#3A3A5A", text_color="#FFFFFF")
        self.opt_date_start.grid(row=0, column=0, pady=(0, 5), sticky="ew")
        
        self.opt_date_end = ctk.CTkOptionMenu(date_frame, values=["End Date"], state="disabled", fg_color="#2A2A3C", button_color="#3A3A5A", text_color="#A0A0B5")
        self.opt_date_end.grid(row=1, column=0, sticky="ew")

        self.chk_backoffice = ctk.CTkCheckBox(self.sidebar_frame, text="Include Backoffice", text_color="#FFFFFF")
        self.chk_backoffice.grid(row=12, column=0, padx=20, pady=(5, 15), sticky="w")

        # --- Config & CTA Buttons ---
        self.sidebar_frame.grid_rowconfigure(13, weight=0) 
        self.btn_config = ctk.CTkButton(self.sidebar_frame, text="⚙️ Market Constraints", command=self.open_market_config, fg_color="transparent", border_width=1, border_color="#A0A0B5", text_color="#FFFFFF", hover_color="#3A3A5A", height=35)
        self.btn_config.grid(row=13, column=0, padx=15, pady=(0, 10), sticky="ew")

        self.btn_run = ctk.CTkButton(self.sidebar_frame, text="▶ Run SLA Outlook", command=self.run_simulation, fg_color="#4CAF50", hover_color="#45a049", font=bold_font, height=40)
        self.btn_run.grid(row=14, column=0, padx=15, pady=(0, 20), sticky="sew")

        # ---------------- MAIN CONTENT (TABS) ---------------- #
        self.tabview = ctk.CTkTabview(self, fg_color="transparent", bg_color="transparent", segmented_button_fg_color="#E2E8F0", segmented_button_selected_color="#FFFFFF", segmented_button_unselected_color="#E2E8F0", text_color="#1E1E2F")
        self.tabview.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.tab_dashboard = self.tabview.add("Dashboard")
        self.tab_tb = self.tabview.add("Team Building Optimizer")
        self.tab_nh = self.tabview.add("New Hire Recommender")
        self.tab_sc = self.tabview.add("Shift Change Simulator")
        self.tab_to = self.tabview.add("Time Off Recommendation")
        self.tab_opt = self.tabview.add("Automated Shift Optimization")
        self.tab_ot = self.tabview.add("Overtime Recommender")

        self.setup_dashboard_tab()
        self.init_market_vars()
        self.setup_tb_optimizer_tab()
        self.setup_nh_tab()
        self.setup_sc_tab()
        self.setup_to_tab()
        self.setup_opt_tab()
        self.setup_ot_tab()
        self.update_idletasks()          # Forces all background UI math to finish instantly
        self.after(50, self.deiconify)   # Reveals the completely assembled window seamlessly

    def export_heatmap_pdf(self):
        if not hasattr(self, 'dashboard_fig') or self.dashboard_fig is None:
            messagebox.showwarning("Warning", "No heatmap generated yet. Please run the simulation first.")
            return
        filepath = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")], title="Save Heatmap as PDF")
        if filepath:
            self.dashboard_fig.savefig(filepath, bbox_inches='tight')
            messagebox.showinfo("Success", f"Heatmap exported successfully to:\n{filepath}")

    def export_ot_excel(self):
        if not hasattr(self, 'df_ot_export') or self.df_ot_export.empty:
            messagebox.showwarning("Warning", "No Overtime data available to export.")
            return
        filepath = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")], title="Save OT Plan as Excel")
        if filepath:
            self.df_ot_export.to_excel(filepath, index=False)
            messagebox.showinfo("Success", f"Overtime plan exported successfully to:\n{filepath}")
            
    def setup_dashboard_tab(self):
        # 1. Kill the default gray background
        self.tab_dashboard.configure(fg_color="transparent") 
        self.tab_dashboard.grid_columnconfigure(0, weight=3)
        self.tab_dashboard.grid_columnconfigure(1, weight=1)
        self.tab_dashboard.grid_rowconfigure(2, weight=1) 

        # --- 1. KPI TOP ROW ---
        self.kpi_frame = ctk.CTkFrame(self.tab_dashboard, fg_color="transparent")
        self.kpi_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=5, pady=(0, 0)) # Tightened top margin
        self.kpi_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # KPI 1: Overall SLA
        self.kpi_card_1 = ctk.CTkFrame(self.kpi_frame, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.kpi_card_1.grid(row=0, column=0, sticky="ew", padx=5)
        ctk.CTkLabel(self.kpi_card_1, text="PREDICTED WEEKLY SLA", text_color="#64748B", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=(12, 0))
        self.lbl_kpi_sla = ctk.CTkLabel(self.kpi_card_1, text="--%", font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_kpi_sla.pack(pady=(2, 12))

        # KPI 2: Phone Volume
        self.kpi_card_2 = ctk.CTkFrame(self.kpi_frame, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.kpi_card_2.grid(row=0, column=1, sticky="ew", padx=5)
        ctk.CTkLabel(self.kpi_card_2, text="TOTAL INBOUND (PHONE)", text_color="#64748B", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=(12, 0))
        self.lbl_kpi_phone_vol = ctk.CTkLabel(self.kpi_card_2, text="--", font=ctk.CTkFont(size=28, weight="bold"), text_color="#0F172A")
        self.lbl_kpi_phone_vol.pack(pady=(2, 12))

        # KPI 3: Chat Volume
        self.kpi_card_3 = ctk.CTkFrame(self.kpi_frame, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.kpi_card_3.grid(row=0, column=2, sticky="ew", padx=5)
        ctk.CTkLabel(self.kpi_card_3, text="TOTAL INBOUND (CHAT)", text_color="#64748B", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=(12, 0))
        self.lbl_kpi_chat_vol = ctk.CTkLabel(self.kpi_card_3, text="--", font=ctk.CTkFont(size=28, weight="bold"), text_color="#0F172A")
        self.lbl_kpi_chat_vol.pack(pady=(2, 12))

        # --- 2. MAIN HEATMAP TITLE ---
        self.lbl_main_title = ctk.CTkLabel(self.tab_dashboard, text="SLA Heatmap Outlook (Aggregated to 30m)", font=ctk.CTkFont(size=15, weight="bold"), text_color="#0F172A")
        self.lbl_main_title.grid(row=1, column=0, sticky="w", padx=10, pady=(12, 4))
        
        self.btn_export_pdf = ctk.CTkButton(self.tab_dashboard, text="📄 Export to PDF", command=self.export_heatmap_pdf, fg_color="#3B82F6", hover_color="#2563EB", font=ctk.CTkFont(weight="bold", size=12), width=130, height=28)
        self.btn_export_pdf.grid(row=1, column=1, sticky="e", padx=10, pady=(12, 4))

        # --- 3. HEATMAP CANVAS ---
        self.plot_frame = ctk.CTkFrame(self.tab_dashboard, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.plot_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # --- 4. RIGHT SIDEBAR (DAILY TRENDS) ---
        self.side_summary_frame = ctk.CTkFrame(self.tab_dashboard, width=220, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.side_summary_frame.grid(row=2, column=1, sticky="nsew", padx=10, pady=(0, 10))
        self.side_summary_frame.grid_propagate(False)

        lbl_side_title = ctk.CTkLabel(self.side_summary_frame, text="Daily SLA Trends", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A")
        lbl_side_title.pack(anchor="w", padx=15, pady=15)

        self.scroll_summary = ctk.CTkScrollableFrame(self.side_summary_frame, fg_color="transparent")
        self.scroll_summary.pack(fill="both", expand=True, padx=5, pady=5)
        
        lbl_empty = ctk.CTkLabel(self.scroll_summary, text="No simulation results yet.", text_color="gray")
        lbl_empty.pack(pady=40)

    def init_market_vars(self):
        # Initializes the data silently in the background
        self.market_vars = {}
        target_markets = [
            ("FR", "07:00", "22:00", "07:00", "22:00", "12", "15", "2", "85", "0", "5"),
            ("UK", "07:30", "22:00", "07:30", "22:00", "10", "14", "2", "85", "0", "5"),
            ("ES", "07:30", "22:30", "07:30", "18:00", "11", "13", "1.5", "85", "0", "5"),
            ("IT", "07:30", "22:00", "07:30", "18:00", "11", "13", "2", "85", "0", "5")
        ]
        for mkt, wd_o, wd_c, we_o, we_c, pt, ct, cc, occ, vmod, abmod in target_markets:
            self.market_vars[mkt] = {
                "wd_o": ctk.StringVar(value=wd_o), "wd_c": ctk.StringVar(value=wd_c), 
                "we_o": ctk.StringVar(value=we_o), "we_c": ctk.StringVar(value=we_c),
                "ph_aht": ctk.StringVar(value=pt), "ch_aht": ctk.StringVar(value=ct), "ch_conc": ctk.StringVar(value=cc), 
                "occ": ctk.StringVar(value=occ), "vol_mod": ctk.StringVar(value=vmod), "abs_mod": ctk.StringVar(value=abmod)
            }
        self.market_settings_window = None

    def open_market_config(self):
        if self.market_settings_window is None or not self.market_settings_window.winfo_exists():
            self.market_settings_window = ctk.CTkToplevel(self)
            self.market_settings_window.title("⚙️ Global Market Constraints")
            self.market_settings_window.geometry("950x400")
            self.market_settings_window.configure(fg_color="#F4F6F9")
            self.market_settings_window.attributes("-topmost", True)
            
            lbl = ctk.CTkLabel(self.market_settings_window, text="Market Global Constraints", font=ctk.CTkFont(size=20, weight="bold"))
            lbl.pack(anchor="w", padx=20, pady=(20, 10))

            # Put EVERYTHING in one single frame so columns align perfectly
            markets_frame = ctk.CTkFrame(self.market_settings_window, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#e0e0e0")
            markets_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

            # Headers on Row 0 (Vol Mod moved to end)
            headers = ["Market", "Wkdy Open", "Wkdy Close", "Wknd Open", "Wknd Close", "Phone AHT", "Chat AHT", "Chat Conc", "Occ (%)", "Abs(%)", "Vol Mod(%)"]
            for col, text in enumerate(headers):
                ctk.CTkLabel(markets_frame, text=text, font=ctk.CTkFont(weight="bold", size=12)).grid(row=0, column=col, padx=8, pady=10)

            # Entries starting on Row 1
            for i, mkt in enumerate(["FR", "UK", "ES", "IT"]):
                row_idx = i + 1
                ctk.CTkLabel(markets_frame, text=mkt, font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=0, pady=10, padx=10)
                mvars = self.market_vars[mkt]
                
                ctk.CTkEntry(markets_frame, textvariable=mvars["wd_o"], width=65).grid(row=row_idx, column=1, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["wd_c"], width=65).grid(row=row_idx, column=2, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["we_o"], width=65).grid(row=row_idx, column=3, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["we_c"], width=65).grid(row=row_idx, column=4, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["ph_aht"], width=65).grid(row=row_idx, column=5, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["ch_aht"], width=65).grid(row=row_idx, column=6, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["ch_conc"], width=65).grid(row=row_idx, column=7, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["occ"], width=65).grid(row=row_idx, column=8, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["abs_mod"], width=65).grid(row=row_idx, column=9, padx=6) # Swapped
                ctk.CTkEntry(markets_frame, textvariable=mvars["vol_mod"], width=65).grid(row=row_idx, column=10, padx=6) # Swapped
        else:
            self.market_settings_window.focus()

    def setup_tb_optimizer_tab(self):
        self.tab_tb.configure(fg_color="transparent")
        self.tab_tb.grid_columnconfigure(0, weight=0, minsize=340) 
        self.tab_tb.grid_columnconfigure(1, weight=1)
        self.tab_tb.grid_rowconfigure(0, weight=1)

        # --- 1. LEFT CONTROLS PANEL ---
        controls_frame = ctk.CTkFrame(self.tab_tb, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        controls_frame.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        controls_frame.grid_propagate(False)

        ctk.CTkLabel(controls_frame, text="Optimizer Config", font=ctk.CTkFont(size=16, weight="bold"), text_color="#0F172A").pack(pady=(20, 10))

        # Modernized Dropdowns
        ctk.CTkLabel(controls_frame, text="Date Range To Analyze:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_tb_start = ctk.CTkOptionMenu(controls_frame, values=["-"], fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", button_hover_color="#CBD5E1", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_tb_start.pack(fill="x", padx=20, pady=2)
        self.opt_tb_end = ctk.CTkOptionMenu(controls_frame, values=["-"], fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", button_hover_color="#CBD5E1", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_tb_end.pack(fill="x", padx=20, pady=(2, 10))

        # Supervisor Filter
        ctk.CTkLabel(controls_frame, text="Filter by Supervisor:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_tb_supervisor = ctk.CTkOptionMenu(controls_frame, values=["All"], command=self.filter_tb_agents, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", button_hover_color="#CBD5E1", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_tb_supervisor.pack(fill="x", padx=20, pady=2)

        # NEW: Search Bar
        self.entry_tb_search = ctk.CTkEntry(controls_frame, placeholder_text="🔍 Search agent name...", border_color="#E2E8F0", fg_color="#F8FAFC", text_color="#0F172A")
        self.entry_tb_search.pack(fill="x", padx=20, pady=(10, 2))
        self.entry_tb_search.bind("<KeyRelease>", self.filter_tb_agents)

        # NEW: Selection Metadata Row (Counter + Reset Link)
        self.meta_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        self.meta_frame.pack(fill="x", padx=20, pady=(5, 0))
        
        self.lbl_selected_count = ctk.CTkLabel(self.meta_frame, text="0 agents selected", font=ctk.CTkFont(size=12, weight="bold"), text_color="#3B82F6")
        self.lbl_selected_count.pack(side="left")
        
        self.btn_clear_selection = ctk.CTkButton(self.meta_frame, text="Clear all", width=60, height=20, fg_color="transparent", hover_color="#F1F5F9", text_color="#EF4444", font=ctk.CTkFont(size=11, underline=True), command=self.clear_agent_selections)
        self.btn_clear_selection.pack(side="right")

        # Agent List
        ctk.CTkLabel(controls_frame, text="Select Agents to Pull Offline:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.agent_list_frame = ctk.CTkScrollableFrame(controls_frame, height=200, fg_color="#F4F6F9", corner_radius=6)
        self.agent_list_frame.pack(fill="both", expand=True, padx=20, pady=5)
        self.agent_checkboxes = {}

        # Buttons
        self.btn_run_tb_fast = ctk.CTkButton(controls_frame, text="⚡ Fast Recommendation", command=lambda: threading.Thread(target=self.run_tb_fast_thread).start(), fg_color="#3B82F6", hover_color="#2563EB", font=ctk.CTkFont(weight="bold"), height=35)
        self.btn_run_tb_fast.pack(fill="x", padx=20, pady=(15, 5))

        self.btn_run_tb_deep = ctk.CTkButton(controls_frame, text="🔍 Deep Simulation", command=lambda: threading.Thread(target=self.run_tb_deep_thread).start(), fg_color="#64748B", hover_color="#475569", font=ctk.CTkFont(weight="bold"), height=35)
        self.btn_run_tb_deep.pack(fill="x", padx=20, pady=5)
        
        self.lbl_progress = ctk.CTkLabel(controls_frame, text="", text_color="#94A3B8", font=ctk.CTkFont(size=12))
        self.lbl_progress.pack(pady=(5, 15))

        # --- 2. RIGHT OUTPUT PANEL ---
        self.tb_output_frame = ctk.CTkFrame(self.tab_tb, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.tb_output_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)

        ctk.CTkLabel(self.tb_output_frame, text="Optimization Results (Top 3 Recommended Days)", font=ctk.CTkFont(size=18, weight="bold"), text_color="#0F172A").pack(pady=(20, 10))

        self.tb_table_frame = ctk.CTkScrollableFrame(self.tb_output_frame, fg_color="transparent")
        self.tb_table_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        lbl_empty = ctk.CTkLabel(self.tb_table_frame, text="Upload schedules & run the optimizer to see results.", text_color="#94A3B8", font=ctk.CTkFont(size=14))
        lbl_empty.pack(pady=40)
            
    def setup_nh_tab(self):
        self.tab_nh.configure(fg_color="transparent")
        self.tab_nh.grid_columnconfigure(0, weight=0, minsize=340)
        self.tab_nh.grid_columnconfigure(1, weight=1)
        self.tab_nh.grid_rowconfigure(0, weight=1)

        # --- 1. LEFT CONTROLS CARD ---
        nh_controls = ctk.CTkFrame(self.tab_nh, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        nh_controls.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        nh_controls.grid_propagate(False)

        ctk.CTkLabel(nh_controls, text="New Hire Inputs", font=ctk.CTkFont(size=16, weight="bold"), text_color="#0F172A").pack(pady=(20, 10))

        # Date & Market Selectors
        ctk.CTkLabel(nh_controls, text="Target Week (Start Date):", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_nh_start = ctk.CTkOptionMenu(nh_controls, values=["-"], command=self.on_nh_start_change, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_nh_start.pack(fill="x", padx=20, pady=2)

        # --- RESTORED MISSING END DATE ---
        self.opt_nh_end = ctk.CTkOptionMenu(nh_controls, values=["-"], state="disabled", fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#A0A0B5")
        self.opt_nh_end.pack(fill="x", padx=20, pady=(2, 10))

        ctk.CTkLabel(nh_controls, text="Target Market:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_nh_market = ctk.CTkOptionMenu(nh_controls, values=["FR"], fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_nh_market.pack(fill="x", padx=20, pady=(2, 15))

        # RESTORED: Number of New Hires Input
        ctk.CTkLabel(nh_controls, text="Number of New Hires:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(5, 2))
        self.entry_nh_count = ctk.CTkEntry(nh_controls, border_color="#E2E8F0", fg_color="#F8FAFC", text_color="#0F172A", font=ctk.CTkFont(weight="bold"))
        self.entry_nh_count.insert(0, "5") # Default value
        self.entry_nh_count.pack(fill="x", padx=20, pady=2)

        # RESTORED: Fast and Deep Buttons mapped to your original engine
        self.btn_run_nh_fast = ctk.CTkButton(nh_controls, text="⚡ Fast Recommendation", command=lambda: threading.Thread(target=self.run_nh_thread, args=("fast",)).start(), fg_color="#3B82F6", hover_color="#2563EB", font=ctk.CTkFont(weight="bold"), height=35)
        self.btn_run_nh_fast.pack(fill="x", padx=20, pady=(25, 5))

        self.btn_run_nh_deep = ctk.CTkButton(nh_controls, text="🔍 Deep Simulation", command=lambda: threading.Thread(target=self.run_nh_thread, args=("deep",)).start(), fg_color="#64748B", hover_color="#475569", font=ctk.CTkFont(weight="bold"), height=35)
        self.btn_run_nh_deep.pack(fill="x", padx=20, pady=5)

        self.lbl_nh_progress = ctk.CTkLabel(nh_controls, text="", text_color="#94A3B8", font=ctk.CTkFont(size=12))
        self.lbl_nh_progress.pack(pady=5)

        # --- 2. RIGHT SUB-VIEWS PANEL ---
        self.nh_output_frame = ctk.CTkFrame(self.tab_nh, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.nh_output_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        
        self.nh_sub_tabs = ctk.CTkTabview(self.nh_output_frame, fg_color="transparent", bg_color="transparent", segmented_button_fg_color="#E2E8F0", segmented_button_selected_color="#FFFFFF", segmented_button_unselected_color="#E2E8F0", text_color="#1E1E2F")
        self.nh_sub_tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.sub_tab_roster = self.nh_sub_tabs.add("New Hire Roster")
        self.sub_tab_daily = self.nh_sub_tabs.add("Daily SLA Impact")
        self.sub_tab_interval = self.nh_sub_tabs.add("Interval Heatmap")

        self.setup_nh_roster_tab()
        self.setup_nh_daily_tab()
        self.setup_nh_interval_tab()

    def setup_nh_roster_tab(self):
        for widget in self.sub_tab_roster.winfo_children(): widget.destroy()
        
        scroll = ctk.CTkScrollableFrame(self.sub_tab_roster, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        # Summary Header Card
        self.nh_summary_card = ctk.CTkFrame(scroll, fg_color="#F8FAFC", corner_radius=6, border_width=1, border_color="#E2E8F0")
        self.nh_summary_card.pack(fill="x", padx=10, pady=10)
        
        self.lbl_nh_needed_summary = ctk.CTkLabel(self.nh_summary_card, text="Required Headcount changes will appear here after calculation.", font=ctk.CTkFont(size=13, weight="bold"), text_color="#475569")
        self.lbl_nh_needed_summary.pack(padx=20, pady=15)

        # Roster Table Content Container
        self.nh_roster_table = ctk.CTkFrame(scroll, fg_color="transparent")
        self.nh_roster_table.pack(fill="both", expand=True, padx=10, pady=5)

    def setup_nh_daily_tab(self):
        for widget in self.sub_tab_daily.winfo_children(): widget.destroy()
        self.nh_daily_table = ctk.CTkScrollableFrame(self.sub_tab_daily, fg_color="transparent")
        self.nh_daily_table.pack(fill="both", expand=True, padx=10, pady=10)
        
        lbl = ctk.CTkLabel(self.nh_daily_table, text="No metrics calculated yet. Click 'Calculate Required FTE'.", text_color="#94A3B8")
        lbl.pack(pady=40)

    def setup_nh_interval_tab(self):
        for widget in self.sub_tab_interval.winfo_children(): widget.destroy()
        self.nh_interval_plot_frame = ctk.CTkFrame(self.sub_tab_interval, fg_color="#ffffff")
        self.nh_interval_plot_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        lbl = ctk.CTkLabel(self.nh_interval_plot_frame, text="No interval projections mapped yet.", text_color="#94A3B8")
        lbl.pack(pady=40)

    def update_nh_roster_ui(self):
        try:
            # 1. Update Roster Summary Card
            try:
                nh_count = int(self.entry_nh_count.get())
            except ValueError:
                nh_count = 0
                
            self.lbl_nh_needed_summary.configure(
                text=f"📊 Recommended Shift Allocation for {nh_count} New Hires:",
                text_color="#1E40AF"
            )
            self.nh_summary_card.configure(fg_color="#E0E7FF", border_color="#BFDBFE")
            
            # 2. Build out Roster Detail Table Grid
            for widget in self.nh_roster_table.winfo_children(): widget.destroy()
            
            if not hasattr(self, 'nh_results_data') or not self.nh_results_data:
                ctk.CTkLabel(self.nh_roster_table, text="No new hires required to hit targets or no valid shifts found.", text_color="#64748B").pack(pady=20)
            else:
                headers = ["New Hire", "Recommended Skill", "Shift Time (9h)", "Recommended Days Off"]
                for col, text in enumerate(headers):
                    ctk.CTkLabel(self.nh_roster_table, text=text, font=ctk.CTkFont(weight="bold", size=12), text_color="#64748B").grid(row=0, column=col, padx=15, pady=10, sticky="w")
                    
                for row, res in enumerate(self.nh_results_data):
                    row_idx = row + 1
                    ctk.CTkLabel(self.nh_roster_table, text=res["NH"], font=ctk.CTkFont(weight="bold"), text_color="#0F172A").grid(row=row_idx, column=0, padx=15, pady=8, sticky="w")
                    ctk.CTkLabel(self.nh_roster_table, text=res["Skill"], text_color="#334155").grid(row=row_idx, column=1, padx=15, pady=8, sticky="w")
                    
                    count_frame = ctk.CTkFrame(self.nh_roster_table, fg_color="#F1F5F9", corner_radius=4)
                    count_frame.grid(row=row_idx, column=2, padx=15, pady=8, sticky="w")
                    ctk.CTkLabel(count_frame, text=res["Shift"], font=ctk.CTkFont(weight="bold"), text_color="#0F172A").pack(padx=12, pady=3)
                    
                    ctk.CTkLabel(self.nh_roster_table, text=res["Days Off"], text_color="#B91C1C", font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=3, padx=15, pady=8, sticky="w")

            # 3. Build out Daily SLA Table
            for widget in self.nh_daily_table.winfo_children(): widget.destroy()
            
            d_headers = ["Date", "Original Expected SLA", "Projected SLA Post New-Hires", "Net Improvement"]
            for col, text in enumerate(d_headers):
                ctk.CTkLabel(self.nh_daily_table, text=text, font=ctk.CTkFont(weight="bold", size=12), text_color="#64748B").grid(row=0, column=col, padx=15, pady=10, sticky="w")
                
            def get_sla_color(sla_val):
                if sla_val < 0.70: return "#EF4444"       # Red
                elif sla_val < 0.80: return "#F59E0B"     # Yellow / Amber
                elif sla_val < 0.81: return "#22C55E"     # Standard Green
                else: return "#059669"                    # Greener (Darker)
                
            if hasattr(self, 'nh_results_data') and self.nh_results_data:
                final_daily_slas = self.nh_results_data[-1]["Daily SLAs"]
                for i, d_str in enumerate(self.nh_tb_dates):
                    row_idx = i + 1
                    orig_sla = self.nh_original_daily_slas[i]
                    post_sla = final_daily_slas[i]
                    
                    ctk.CTkLabel(self.nh_daily_table, text=d_str, font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=0, padx=15, pady=8, sticky="w")
                    
                    # Apply color logic to Original SLA
                    orig_color = get_sla_color(orig_sla)
                    ctk.CTkLabel(self.nh_daily_table, text=f"{orig_sla*100:.1f}%", text_color=orig_color, font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=1, padx=15, pady=8, sticky="w")
                    
                    # Apply color logic to Projected SLA
                    post_color = get_sla_color(post_sla)
                    ctk.CTkLabel(self.nh_daily_table, text=f"{post_sla*100:.1f}%", font=ctk.CTkFont(weight="bold"), text_color=post_color).grid(row=row_idx, column=2, padx=15, pady=8, sticky="w")
                    
                    diff = post_sla - orig_sla
                    diff_text = f"+{diff*100:.1f}%" if diff > 0 else "0.0%"
                    ctk.CTkLabel(self.nh_daily_table, text=diff_text, text_color="#2563EB" if diff > 0 else "#94A3B8", font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=3, padx=15, pady=8, sticky="w")

                # Total row
                row_idx = len(self.nh_tb_dates) + 1
                ctk.CTkLabel(self.nh_daily_table, text="Total Period", font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=0, padx=15, pady=15, sticky="w")
                
                orig_tot_color = get_sla_color(self.nh_original_overall_sla)
                ctk.CTkLabel(self.nh_daily_table, text=f"{self.nh_original_overall_sla*100:.1f}%", text_color=orig_tot_color, font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=1, padx=15, pady=15, sticky="w")
                
                final_overall = self.nh_results_data[-1]["New SLA"]
                final_tot_color = get_sla_color(final_overall)
                ctk.CTkLabel(self.nh_daily_table, text=f"{final_overall*100:.1f}%", font=ctk.CTkFont(weight="bold"), text_color=final_tot_color).grid(row=row_idx, column=2, padx=15, pady=15, sticky="w")

            # 4. Trigger the smoothed out canvas heatmap update
            if hasattr(self, 'nh_final_merged_df') and not self.nh_final_merged_df.empty:
                self.render_heatmap(self.nh_final_merged_df, parent_frame=self.nh_interval_plot_frame)
                
            if hasattr(self, 'lbl_nh_progress') and hasattr(self, 'nh_mode'):
                self.lbl_nh_progress.configure(text=f"Optimization completed ({self.nh_mode.upper()}).")
                
        except Exception as e:
            print(f"UI Update Error: {e}")

    def update_nh_heatmap_tab(self):
        if hasattr(self, 'df_nh_boosted') and not self.df_nh_boosted.empty:
            self.render_heatmap(self.df_nh_boosted, parent_frame=self.nh_interval_plot_frame)

    def apply_nh_roster(self):
        # Safe placeholder so the app boots. We can wire the math here later!
        if hasattr(self, 'lbl_nh_status'):
            self.lbl_nh_status.configure(text="✅ Roster saved to memory!", text_color="#4CAF50")

    def setup_sc_tab(self):
        self.tab_sc.configure(fg_color="transparent")
        self.tab_sc.grid_columnconfigure(0, weight=0, minsize=340)
        self.tab_sc.grid_columnconfigure(1, weight=1)
        self.tab_sc.grid_rowconfigure(0, weight=1)

        # --- LEFT CONTROLS CARD ---
        sc_controls = ctk.CTkFrame(self.tab_sc, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        sc_controls.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        sc_controls.grid_propagate(False)

        ctk.CTkLabel(sc_controls, text="Shift Change Config", font=ctk.CTkFont(size=16, weight="bold"), text_color="#0F172A").pack(pady=(20, 10))

        ctk.CTkLabel(sc_controls, text="Target Market:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_sc_market = ctk.CTkOptionMenu(sc_controls, values=["None"], fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_sc_market.pack(fill="x", padx=20, pady=2)

        ctk.CTkLabel(sc_controls, text="Date Range (7 Days):", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_sc_start = ctk.CTkOptionMenu(sc_controls, values=["-"], command=self.on_sc_start_change, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_sc_start.pack(fill="x", padx=20, pady=2)
        self.opt_sc_end = ctk.CTkOptionMenu(sc_controls, values=["-"], state="disabled", fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#A0A0B5")
        self.opt_sc_end.pack(fill="x", padx=20, pady=(2, 10))

        # --- NEW: SEARCH BAR ---
        self.entry_sc_search = ctk.CTkEntry(sc_controls, placeholder_text="🔍 Search agent name/email...", border_color="#E2E8F0", fg_color="#F8FAFC", text_color="#0F172A")
        self.entry_sc_search.pack(fill="x", padx=20, pady=(10, 5))
        self.entry_sc_search.bind("<KeyRelease>", self.filter_sc_agents)

        self.btn_sc_load_agents = ctk.CTkButton(sc_controls, text="📥 Load Agents", command=self.load_sc_agents, fg_color="#3B82F6", hover_color="#2563EB", font=ctk.CTkFont(weight="bold"), height=35)
        self.btn_sc_load_agents.pack(fill="x", padx=20, pady=5)

        self.btn_sc_run = ctk.CTkButton(sc_controls, text="▶ Run SLA Simulation", command=lambda: threading.Thread(target=self.run_sc_thread).start(), fg_color="#4CAF50", hover_color="#45a049", font=ctk.CTkFont(weight="bold"), height=38)
        self.btn_sc_run.pack(fill="x", padx=20, pady=(15, 5))
        
        self.lbl_sc_progress = ctk.CTkLabel(sc_controls, text="", text_color="#94A3B8", font=ctk.CTkFont(size=12))
        self.lbl_sc_progress.pack(pady=5)

        # --- RIGHT OUTPUT PANEL ---
        self.sc_output_frame = ctk.CTkFrame(self.tab_sc, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.sc_output_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        self.sc_output_frame.grid_rowconfigure(1, weight=2) 
        self.sc_output_frame.grid_rowconfigure(2, weight=1)
        self.sc_output_frame.grid_columnconfigure(0, weight=1)

        # 1. FIXED HEADER
        self.sc_header_frame = ctk.CTkFrame(self.sc_output_frame, fg_color="transparent", height=40)
        self.sc_header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        self.sc_header_frame.pack_propagate(False)

        # 2. SCROLLABLE AGENTS
        self.sc_agent_frame = ctk.CTkScrollableFrame(self.sc_output_frame, fg_color="transparent")
        self.sc_agent_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        ctk.CTkLabel(self.sc_agent_frame, text="Select parameters and click Load Agents", text_color="#94A3B8").pack(pady=40)

        # 3. DAILY SLA RESULTS
        self.sc_daily_frame = ctk.CTkScrollableFrame(self.sc_output_frame, fg_color="#F8FAFC", corner_radius=8, border_width=1, border_color="#E2E8F0")
        self.sc_daily_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(self.sc_daily_frame, text="Simulation results will appear here", text_color="#94A3B8").pack(pady=20)

    def filter_sc_agents(self, event=None):
        if not hasattr(self, 'sc_agent_row_frames'): return
        search_term = self.entry_sc_search.get().lower() if hasattr(self, 'entry_sc_search') else ""
        
        for agent, data in self.sc_agent_row_frames.items():
            frame = data["frame"]
            email = data["email"].lower()
            if search_term in agent.lower() or search_term in email:
                frame.pack(fill="x", pady=2, padx=2)
            else:
                frame.pack_forget()

    def load_sc_agents(self):
        if not hasattr(self, 'df_sch_raw') or self.df_sch_raw.empty:
            messagebox.showwarning("Warning", "Please load schedule file first.")
            return

        target_mkt = self.opt_sc_market.get()
        if target_mkt == "None":
            messagebox.showwarning("Warning", "Please select a target market.")
            return
            
        start_date = self.opt_sc_start.get()
        end_date = self.opt_sc_end.get()
        if start_date == "-" or end_date == "-":
            messagebox.showwarning("Warning", "Please select a valid date range.")
            return
            
        # Get agents & dynamically find email column
        self.emp_col = next((c for c in ['Employee Name', 'Name', 'Agent'] if c in self.df_sch_raw.columns), None)
        self.email_col = next((c for c in self.df_sch_raw.columns if 'email' in c.lower() or 'login' in c.lower() or 'user id' in c.lower()), None)
        
        if not self.emp_col: return

        df_sch_mod = self.df_sch_raw[self.df_sch_raw['Scheduling Period'].str.contains(target_mkt, na=False, case=False)]
        agents = sorted(df_sch_mod[self.emp_col].dropna().unique())
        
        # Clear containers
        for widget in self.sc_header_frame.winfo_children(): widget.destroy()
        for widget in self.sc_agent_frame.winfo_children(): widget.destroy()
            
        if not agents:
            ctk.CTkLabel(self.sc_agent_frame, text="No agents found for this market.", text_color="#94A3B8").pack(pady=20)
            return

        # --- 7 COLUMNS NOW (Email added to the front) ---
        col_widths = [160, 160, 115, 100, 100, 100, 240]
        headers = ["Email Address", "Agent Name", "Modify Skill?", "Weekday Start", "Sat Start", "Sun Start", "Days Off (Select 2)"]
        
        self.sc_header_frame.configure(fg_color="#1E1E2F", corner_radius=6)
        for col, text in enumerate(headers):
            wrapper = ctk.CTkFrame(self.sc_header_frame, width=col_widths[col], height=30, fg_color="transparent")
            wrapper.pack(side="left", fill="y", padx=5)
            wrapper.pack_propagate(False)
            ctk.CTkLabel(wrapper, text=text, font=ctk.CTkFont(weight="bold", size=11), text_color="#FFFFFF").pack(anchor="w", pady=6, padx=5)

        mkt_vars = self.market_vars[target_mkt]
        wd_o, wd_c = mkt_vars["wd_o"].get(), mkt_vars["wd_c"].get()
        we_o, we_c = mkt_vars["we_o"].get(), mkt_vars["we_c"].get()

        def get_valid_starts(open_str, close_str):
            if open_str == "Closed" or close_str == "Closed": return ["Closed"]
            o_h, o_m = map(int, open_str.split(':'))
            c_h, c_m = map(int, close_str.split(':'))
            o_mins = o_h * 60 + o_m
            c_mins = c_h * 60 + c_m
            max_start_mins = c_mins - 9 * 60
            valid_starts = ["Unchanged"]
            for h in range(0, 24):
                for m in [0, 30]:
                    mins = h * 60 + m
                    if o_mins <= mins <= max_start_mins:
                        valid_starts.append(f"{h:02d}:{m:02d}")
            if len(valid_starts) == 1:
                valid_starts.append("No Valid Shift")
            return valid_starts

        wd_starts = get_valid_starts(wd_o, wd_c)
        we_starts = get_valid_starts(we_o, we_c)
                
        skill_opts = ["Unchanged", "Phone & Chat", "Phone", "Chat"]
        days_labels = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
        
        self.sc_agent_vars = {}
        self.sc_agent_row_frames = {} # To store frames for the Search Bar
        
        dd_kwargs = {
            "fg_color": "#ffffff", "button_color": "#F1F5F9", 
            "text_color": "#0F172A", "dropdown_fg_color": "#ffffff", 
            "dropdown_text_color": "#0F172A", "dropdown_hover_color": "#F1F5F9",
            "height": 28
        }
        
        # --- BUILD ROWS WITH EMAIL & HIGHLIGHTS ---
        for i, agent in enumerate(agents):
            bg_color = "#F8FAFC" if i % 2 == 0 else "#ffffff"
            row_frame = ctk.CTkFrame(self.sc_agent_frame, fg_color=bg_color, corner_radius=6)
            row_frame.pack(fill="x", pady=2, padx=2)
            
            email_val = str(df_sch_mod[df_sch_mod[self.emp_col] == agent][self.email_col].iloc[0]) if self.email_col else "N/A"
            self.sc_agent_row_frames[agent] = {"frame": row_frame, "email": email_val}
            
            skill_var = ctk.StringVar(value="Unchanged")
            start_wd_var = ctk.StringVar(value="Unchanged")
            start_sa_var = ctk.StringVar(value="Unchanged")
            start_su_var = ctk.StringVar(value="Unchanged")
            day_vars = [ctk.IntVar(value=0) for _ in days_labels]
            
            def check_modification(val=None, rf=row_frame, orig_bg=bg_color, 
                                   sv=skill_var, wd=start_wd_var, sa=start_sa_var, 
                                   su=start_su_var, dvs=day_vars):
                if (sv.get() != "Unchanged" or wd.get() != "Unchanged" or 
                    sa.get() != "Unchanged" or su.get() != "Unchanged" or 
                    sum(v.get() for v in dvs) > 0):
                    rf.configure(fg_color="#FEF9C3")
                else:
                    rf.configure(fg_color=orig_bg)
            
            # OPTIMIZATION: Stripped out all nested wrapper frames. 
            # Applying width and anchor directly to the widgets massively improves scroll speed.
            
            ctk.CTkLabel(row_frame, text=email_val, font=ctk.CTkFont(size=11), text_color="#475569", width=col_widths[0], anchor="w").grid(row=0, column=0, padx=(10, 5), pady=6)
            ctk.CTkLabel(row_frame, text=agent, font=ctk.CTkFont(weight="bold", size=11), text_color="#1E293B", width=col_widths[1], anchor="w").grid(row=0, column=1, padx=5, pady=6)
            
            ctk.CTkOptionMenu(row_frame, variable=skill_var, values=skill_opts, width=col_widths[2]-10, command=check_modification, **dd_kwargs).grid(row=0, column=2, padx=5, pady=6)
            ctk.CTkOptionMenu(row_frame, variable=start_wd_var, values=wd_starts, width=col_widths[3]-10, command=check_modification, **dd_kwargs).grid(row=0, column=3, padx=5, pady=6)
            ctk.CTkOptionMenu(row_frame, variable=start_sa_var, values=we_starts, width=col_widths[4]-10, command=check_modification, **dd_kwargs).grid(row=0, column=4, padx=5, pady=6)
            ctk.CTkOptionMenu(row_frame, variable=start_su_var, values=we_starts, width=col_widths[5]-10, command=check_modification, **dd_kwargs).grid(row=0, column=5, padx=5, pady=6)
            
            # The only frame left is the one holding the day pills
            w6 = ctk.CTkFrame(row_frame, fg_color="transparent")
            w6.grid(row=0, column=6, padx=5, pady=4, sticky="w")
            
            for d_idx, d_name in enumerate(days_labels):
                var = day_vars[d_idx]
                btn = ctk.CTkButton(
                    w6, text=d_name, width=28, height=28, corner_radius=14, 
                    fg_color="#E2E8F0", text_color="#64748B", hover_color="#CBD5E1", 
                    font=ctk.CTkFont(weight="bold", size=11)
                )
                
                def toggle(b=btn, v=var, all_v=day_vars, tracker=check_modification):
                    if v.get() == 0:
                        if sum(x.get() for x in all_v) >= 2: return 
                        v.set(1)
                        b.configure(fg_color="#EF4444", text_color="#ffffff", hover_color="#DC2626") 
                    else:
                        v.set(0)
                        b.configure(fg_color="#E2E8F0", text_color="#64748B", hover_color="#CBD5E1") 
                    tracker()
                    
                btn.configure(command=toggle)
                btn.pack(side="left", padx=2)
            
            self.sc_agent_vars[agent] = {
                "skill": skill_var,
                "start_wd": start_wd_var,
                "start_sat": start_sa_var,
                "start_sun": start_su_var,
                "days_off": day_vars
            }
    def run_sc_thread(self):
        self.lbl_sc_progress.configure(text="Starting SLA Simulation...")
        
        target_mkt = self.opt_sc_market.get()
        start_date = self.opt_sc_start.get()
        fct = self.fct_path.get()
        
        if not hasattr(self, 'df_sch_raw') or getattr(self, 'df_sch_raw', None) is None or getattr(self, 'df_sch_raw').empty:
            self.lbl_sc_progress.configure(text="Error: Schedule not loaded")
            return
            
        if not hasattr(self, 'sc_agent_vars') or not self.sc_agent_vars:
            self.lbl_sc_progress.configure(text="Error: No agents loaded")
            return
            
        market_hours = {}
        for mkt, vars in self.market_vars.items():
            market_hours[mkt] = {
                "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                "weekend": (vars["we_o"].get(), vars["we_c"].get())
            }
            
        df_forecast = self.parse_fct(fct)
        df_sch_current = self.df_sch_raw.copy()
        target_markets = [target_mkt]
        
        tb_dates = []
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        curr = start_dt
        for _ in range(7):
            tb_dates.append(curr.strftime("%Y-%m-%d"))
            curr += timedelta(days=1)
            
        # 1) Calculate baseline SLA
        init_slas = []
        init_vols = []
        for d_str in tb_dates:
            df_merged = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, d_str, d_str)
            if not df_merged.empty:
                init_slas.append(np.average(df_merged['SLA'], weights=df_merged['Volume']) if df_merged['Volume'].sum() > 0 else df_merged['SLA'].mean())
                init_vols.append(df_merged['Volume'].sum())
            else:
                init_slas.append(0.0)
                init_vols.append(0)
                
        if sum(init_vols) > 0:
            init_overall_sla = np.average(init_slas, weights=init_vols)
        else:
            init_overall_sla = np.mean(init_slas) if init_slas else 0
            
        # 2) Process modified agents
        modified_agents = []
        for agent, vars in self.sc_agent_vars.items():
            s = vars["skill"].get()
            st_wd = vars["start_wd"].get()
            st_sa = vars["start_sat"].get()
            st_su = vars["start_sun"].get()
            
            # Read the pill array back into a list of integers [e.g., 5, 6 for Sat/Sun]
            do_list = [i for i, v in enumerate(vars["days_off"]) if v.get() == 1]
            
            if s != "Unchanged" or st_wd != "Unchanged" or st_sa != "Unchanged" or st_su != "Unchanged" or len(do_list) > 0:
                modified_agents.append((agent, s, st_wd, st_sa, st_su, do_list))
                
        emp_col = self.emp_col
        mod_agent_names = [x[0] for x in modified_agents]
        
        # Remove modified agents entirely from current copy
        df_sch_sim = df_sch_current[~df_sch_current[emp_col].isin(mod_agent_names)].copy()
        
        new_rows = []
        # Fallback values from original schedule
        for agent, skill_opt, st_wd, st_sa, st_su, do_list in modified_agents:
            agent_original = df_sch_current[df_sch_current[emp_col] == agent]
            
            # Find an original start time & skill if unmodified
            fallback_st = None
            fallback_skill = "Phone & Chat"
            orig_off_days = []
            
            for d_str in tb_dates:
                dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
                base_date_str = dt_obj.strftime("%m/%d/%Y")
                wd = dt_obj.weekday()
                
                # Check original schedule on this day
                orig_day = agent_original[agent_original['Date'] == base_date_str]
                if not orig_day.empty:
                    shift_ass = str(orig_day.iloc[0].get('Shift Assignment', ''))
                    # Match time
                    time_match = re.search(r'(\d{2}:\d{2}\s*[AP]M)\s*-', shift_ass)
                    if time_match and not fallback_st:
                        time_str = time_match.group(1)
                        try:
                            fallback_st = datetime.strptime(time_str, "%I:%M %p").strftime("%H:%M")
                        except: pass
                    
                    if "Phone & Chat" in shift_ass: fallback_skill = "Phone & Chat"
                    elif "Phone" in shift_ass: fallback_skill = "Phone"
                    elif "Chat" in shift_ass: fallback_skill = "Chat"
                else:
                    orig_off_days.append(wd)
                    
            final_skill = skill_opt if skill_opt != "Unchanged" else fallback_skill
            final_off_pair = do_list if len(do_list) == 2 else (orig_off_days if len(orig_off_days) >= 2 else [5, 6])
            
            # Generate 7 days for this agent
            for d_str in tb_dates:
                dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
                base_date_str = dt_obj.strftime("%m/%d/%Y")
                wd = dt_obj.weekday()
                
                if wd in final_off_pair:
                    continue
                    
                if wd < 5:
                    day_start_opt = st_wd
                elif wd == 5:
                    day_start_opt = st_sa
                else:
                    day_start_opt = st_su
                    
                final_start = day_start_opt if day_start_opt != "Unchanged" else (fallback_st if fallback_st else "08:00")
                if final_start in ["Closed", "No Valid Shift"]: continue
                
                st_dt = datetime.strptime(final_start, "%H:%M")
                end_dt = st_dt + timedelta(hours=9)
                b1_s = st_dt + timedelta(hours=1.5)
                b1_e = b1_s + timedelta(minutes=15)
                l_s = st_dt + timedelta(hours=3.5)
                l_e = l_s + timedelta(hours=1)
                b2_s = st_dt + timedelta(hours=7.5)
                b2_e = b2_s + timedelta(minutes=15)
                
                start_str = f"{base_date_str} {st_dt.strftime('%I:%M %p')}"
                end_str = f"{base_date_str} {end_dt.strftime('%I:%M %p')}"
                shift_assign_str = f"{start_str} - {end_str} {final_skill}"
                events_str = f"Break {base_date_str} {b1_s.strftime('%I:%M %p')} - {base_date_str} {b1_e.strftime('%I:%M %p')} ; Lunch {base_date_str} {l_s.strftime('%I:%M %p')} - {base_date_str} {l_e.strftime('%I:%M %p')} ; Break {base_date_str} {b2_s.strftime('%I:%M %p')} - {base_date_str} {b2_e.strftime('%I:%M %p')}"
                
                new_rows.append({
                    "Date": base_date_str,
                    "Scheduling Period": target_mkt,
                    "Shift Assignment": shift_assign_str,
                    "Shift Events": events_str,
                    emp_col: agent
                })
                
        if new_rows:
            df_sch_sim = pd.concat([df_sch_sim, pd.DataFrame(new_rows)], ignore_index=True)
            
        # 3) Calculate Simulated SLA
        sim_slas = []
        sim_vols = []
        for d_str in tb_dates:
            df_merged = self.core_math_engine(df_forecast, df_sch_sim, target_markets, market_hours, d_str, d_str)
            if not df_merged.empty:
                sim_slas.append(np.average(df_merged['SLA'], weights=df_merged['Volume']) if df_merged['Volume'].sum() > 0 else df_merged['SLA'].mean())
                sim_vols.append(df_merged['Volume'].sum())
            else:
                sim_slas.append(0.0)
                sim_vols.append(0)
                
        if sum(sim_vols) > 0:
            sim_overall_sla = np.average(sim_slas, weights=sim_vols)
        else:
            sim_overall_sla = np.mean(sim_slas) if sim_slas else 0
            
        # --- Update UI Table with 4-Tier Colors ---
        for widget in self.sc_daily_frame.winfo_children():
            widget.destroy()
            
        headers_daily = ["Date", "SLA Before (Base)", "SLA After (Simulated)", "Net Impact"]
        for col, text in enumerate(headers_daily):
            ctk.CTkLabel(self.sc_daily_frame, text=text, font=ctk.CTkFont(weight="bold", size=12), text_color="#64748B").grid(row=0, column=col, padx=15, pady=10, sticky="w")
            
        def get_sla_color(sla_val):
            if sla_val < 0.70: return "#EF4444"
            elif sla_val < 0.80: return "#F59E0B"
            elif sla_val < 0.81: return "#22C55E"
            else: return "#059669"
            
        for i, d_str in enumerate(tb_dates):
            row_idx = i + 1
            orig_sla = init_slas[i]
            post_sla = sim_slas[i]
            
            ctk.CTkLabel(self.sc_daily_frame, text=d_str, font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=0, padx=15, pady=8, sticky="w")
            
            orig_color = get_sla_color(orig_sla)
            ctk.CTkLabel(self.sc_daily_frame, text=f"{orig_sla * 100:.1f}%", text_color=orig_color, font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=1, padx=15, pady=8, sticky="w")
            
            post_color = get_sla_color(post_sla)
            ctk.CTkLabel(self.sc_daily_frame, text=f"{post_sla * 100:.1f}%", text_color=post_color, font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=2, padx=15, pady=8, sticky="w")
            
            diff = post_sla - orig_sla
            diff_text = f"{diff*100:+.1f}%"
            diff_color = "#2563EB" if diff > 0 else ("#EF4444" if diff < 0 else "#94A3B8")
            ctk.CTkLabel(self.sc_daily_frame, text=diff_text, text_color=diff_color, font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=3, padx=15, pady=8, sticky="w")
            
        row_idx = len(tb_dates) + 1
        ctk.CTkLabel(self.sc_daily_frame, text="Total Period", font=ctk.CTkFont(weight="bold")).grid(row=row_idx, column=0, padx=15, pady=15, sticky="w")
        
        orig_tot_color = get_sla_color(init_overall_sla)
        ctk.CTkLabel(self.sc_daily_frame, text=f"{init_overall_sla * 100:.1f}%", font=ctk.CTkFont(weight="bold"), text_color=orig_tot_color).grid(row=row_idx, column=1, padx=15, pady=15, sticky="w")
        
        sim_tot_color = get_sla_color(sim_overall_sla)
        ctk.CTkLabel(self.sc_daily_frame, text=f"{sim_overall_sla * 100:.1f}%", font=ctk.CTkFont(weight="bold"), text_color=sim_tot_color).grid(row=row_idx, column=2, padx=15, pady=15, sticky="w")
        
        # Clear impact cell for total
        ctk.CTkLabel(self.sc_daily_frame, text="").grid(row=row_idx, column=3)
        
        self.lbl_sc_progress.configure(text="Simulation completed.")

    def setup_to_tab(self):
        self.tab_to.configure(fg_color="transparent")
        self.tab_to.grid_columnconfigure(0, weight=0, minsize=340)
        self.tab_to.grid_columnconfigure(1, weight=1)
        self.tab_to.grid_rowconfigure(0, weight=1)
        
        # --- LEFT CONTROLS CARD ---
        to_controls = ctk.CTkFrame(self.tab_to, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        to_controls.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        to_controls.grid_propagate(False)
        
        ctk.CTkLabel(to_controls, text="Time Off Recommendation", font=ctk.CTkFont(size=16, weight="bold"), text_color="#0F172A").pack(pady=(20, 10))
        
        ctk.CTkLabel(to_controls, text="Target Market:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_to_market = ctk.CTkOptionMenu(to_controls, values=["None"], command=self.load_to_agents, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_to_market.pack(fill="x", padx=20, pady=2)
        
        ctk.CTkLabel(to_controls, text="Date Range:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_to_start = ctk.CTkOptionMenu(to_controls, values=["-"], command=self.on_to_start_change, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_to_start.pack(fill="x", padx=20, pady=2)
        
        # FIX 1: Removed state="disabled" so you can freely pick any End Date!
        self.opt_to_end = ctk.CTkOptionMenu(to_controls, values=["-"], command=self.on_to_end_change, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_to_end.pack(fill="x", padx=20, pady=(2, 15))
        
        # --- Segmented Button Mode Switcher ---
        self.to_mode_var = ctk.StringVar(value="Macro Planner")
        self.seg_to_mode = ctk.CTkSegmentedButton(to_controls, values=["Macro Planner", "Micro Request"], variable=self.to_mode_var, command=self.update_to_ui, selected_color="#3B82F6", unselected_color="#F1F5F9", selected_hover_color="#2563EB", unselected_hover_color="#E2E8F0", text_color="#0F172A")
        self.seg_to_mode.pack(fill="x", padx=20, pady=(5, 15))
        
        # Micro specific frame (Hidden by default)
        self.to_micro_frame = ctk.CTkFrame(to_controls, fg_color="transparent")
        
        # --- NEW: MICRO SEARCH BAR ---
        self.entry_to_search = ctk.CTkEntry(self.to_micro_frame, placeholder_text="🔍 Search agent name...", border_color="#E2E8F0", fg_color="#F8FAFC", text_color="#0F172A")
        self.entry_to_search.pack(fill="x", pady=(0, 10))
        self.entry_to_search.bind("<KeyRelease>", self.filter_to_agents)
        
        ctk.CTkLabel(self.to_micro_frame, text="Select Agent to Edit:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", pady=(0, 2))
        self.opt_to_agent = ctk.CTkOptionMenu(self.to_micro_frame, values=["None"], command=self.generate_micro_grid, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_to_agent.pack(fill="x", pady=2)
        
        self.micro_grid_frame = ctk.CTkScrollableFrame(self.to_micro_frame, height=140, fg_color="#F8FAFC", corner_radius=6, border_color="#E2E8F0", border_width=1)
        self.micro_grid_frame.pack(fill="x", pady=(10, 0))
        self.micro_grid_vars = {}
        
        self.btn_to_run = ctk.CTkButton(to_controls, text="▶ Run Simulation", command=lambda: threading.Thread(target=self.run_to_thread).start(), fg_color="#4CAF50", hover_color="#45a049", font=ctk.CTkFont(weight="bold"), height=38)
        self.btn_to_run.pack(fill="x", padx=20, pady=(20, 5))
        
        self.lbl_to_progress = ctk.CTkLabel(to_controls, text="", text_color="#94A3B8", font=ctk.CTkFont(size=12))
        self.lbl_to_progress.pack(pady=5)
        
        # --- RIGHT OUTPUT PANEL ---
        self.to_output_frame = ctk.CTkFrame(self.tab_to, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.to_output_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        self.to_output_frame.grid_rowconfigure(1, weight=1)
        self.to_output_frame.grid_columnconfigure(0, weight=1)

        # 1. FIXED HEADER
        self.to_header_frame = ctk.CTkFrame(self.to_output_frame, fg_color="transparent", height=40)
        self.to_header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        self.to_header_frame.pack_propagate(False)

        # 2. SCROLLABLE RESULTS GRID
        self.to_content_frame = ctk.CTkScrollableFrame(self.to_output_frame, fg_color="transparent")
        self.to_content_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        ctk.CTkLabel(self.to_content_frame, text="Select mode and run simulation.", text_color="#94A3B8").pack(pady=40)
        
        self.update_to_ui()

    def update_to_ui(self, *args):
        if hasattr(self, 'to_mode_var'):
            if self.to_mode_var.get() == "Macro Planner":
                self.to_micro_frame.pack_forget()
            else:
                self.to_micro_frame.pack(fill="x", padx=20, pady=5, before=self.btn_to_run)
                self.load_to_agents()  

    def on_to_start_change(self, val):
        if hasattr(self, 'to_dates'):
            idx = self.to_dates.index(val) if val in self.to_dates else 0
            self.opt_to_end.configure(values=self.to_dates[idx:])
            if self.opt_to_end.get() not in self.to_dates[idx:]:
                self.opt_to_end.set(self.to_dates[-1])
        if hasattr(self, 'to_mode_var') and self.to_mode_var.get() != "Macro Planner":
            self.load_to_agents()

    def on_to_end_change(self, val):
        if hasattr(self, 'to_mode_var') and self.to_mode_var.get() != "Macro Planner":
            self.load_to_agents()

    def load_to_agents(self, *args):
        if not hasattr(self, 'df_sch_raw') or self.df_sch_raw.empty: return
        target_mkt = self.opt_to_market.get()
        if target_mkt == "None": return
        
        self.emp_col = next((c for c in ['Employee Name', 'Name', 'Agent'] if c in self.df_sch_raw.columns), None)
        if not self.emp_col: return
        
        df_sch_mod = self.df_sch_raw[self.df_sch_raw['Scheduling Period'].str.contains(target_mkt, na=False, case=False)]
        
        # Save all agents to the app state so the search filter can use it
        self.to_all_agents = sorted(df_sch_mod[self.emp_col].dropna().unique())
        self.filter_to_agents() # Triggers the dropdown to populate

    def filter_to_agents(self, event=None):
        if not hasattr(self, 'to_all_agents'): return
        
        search_term = self.entry_to_search.get().lower() if hasattr(self, 'entry_to_search') else ""
        filtered_agents = [ag for ag in self.to_all_agents if search_term in str(ag).lower()]
        
        if filtered_agents:
            self.opt_to_agent.configure(values=filtered_agents)
            if self.opt_to_agent.get() not in filtered_agents:
                self.opt_to_agent.set(filtered_agents[0])
        else:
            self.opt_to_agent.configure(values=["None"])
            self.opt_to_agent.set("None")
            
        self.generate_micro_grid()

    def generate_micro_grid(self, *args):
        for widget in self.micro_grid_frame.winfo_children():
            widget.destroy()
        self.micro_grid_vars.clear()
        
        start_date = self.opt_to_start.get()
        end_date = self.opt_to_end.get()
        if start_date == "-" or end_date == "-": return
        
        try:
            d1 = datetime.strptime(start_date, "%Y-%m-%d")
            d2 = datetime.strptime(end_date, "%Y-%m-%d")
            curr = d1
            
            # FIX 2: Stripped out border keyword arguments so Tkinter stops crashing!
            m_kwargs = {"fg_color": "#ffffff", "button_color": "#E2E8F0", "text_color": "#0F172A", "height": 26}
            
            while curr <= d2:
                d_str = curr.strftime("%Y-%m-%d")
                row_f = ctk.CTkFrame(self.micro_grid_frame, fg_color="transparent")
                row_f.pack(fill="x", pady=2)
                
                ctk.CTkLabel(row_f, text=curr.strftime("%a %d %b"), font=ctk.CTkFont(weight="bold", size=11), text_color="#1E293B", width=70, anchor="w").pack(side="left", padx=5)
                
                var = ctk.StringVar(value="Working (No Time Off)")
                
                # Modernized SaaS dropdown style to match the rest of the app
                opt = ctk.CTkOptionMenu(
                    row_f, 
                    values=["Working (No Time Off)", "Full Day", "1st Half", "2nd Half"], 
                    variable=var, 
                    width=160,
                    fg_color="#F4F6F9", 
                    button_color="#E2E8F0", 
                    text_color="#0F172A", 
                    dropdown_fg_color="#ffffff", 
                    dropdown_text_color="#0F172A", 
                    dropdown_hover_color="#F1F5F9",
                    height=26
                )
                opt.pack(side="left", padx=10)
                self.micro_grid_vars[d_str] = var
                curr += timedelta(days=1)
                
        except Exception as e:
            print("Grid error:", e)

    def run_to_thread(self):
        mode = self.to_mode_var.get()
        if mode == "Macro Planner":
            self.run_to_macro()
        else:
            self.run_to_micro()

    def run_to_macro(self):
        self.lbl_to_progress.configure(text="Running Macro Capacity Planner...")
        target_mkt = self.opt_to_market.get()
        start_date = self.opt_to_start.get()
        end_date = self.opt_to_end.get()
        fct = self.fct_path.get()
        
        if not hasattr(self, 'df_sch_raw') or getattr(self, 'df_sch_raw', None) is None or getattr(self, 'df_sch_raw').empty:
            self.lbl_to_progress.configure(text="Error: Schedule not loaded")
            return
            
        market_hours = {}
        for mkt, vars in self.market_vars.items():
            market_hours[mkt] = {
                "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                "weekend": (vars["we_o"].get(), vars["we_c"].get())
            }
            
        df_forecast = self.parse_fct(fct)
        df_sch_current = self.df_sch_raw.copy()
        target_markets = [target_mkt]
        
        tb_dates = []
        d1 = datetime.strptime(start_date, "%Y-%m-%d")
        d2 = datetime.strptime(end_date, "%Y-%m-%d")
        curr = d1
        while curr <= d2:
            tb_dates.append(curr.strftime("%Y-%m-%d"))
            curr += timedelta(days=1)
            
        results = []
        
        for d_str in tb_dates:
            dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
            base_date_str = dt_obj.strftime("%m/%d/%Y")
            df_merged = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, d_str, d_str)
            if df_merged.empty: continue
            
            # Map of internal 15min variances:
            variance_map = {}
            for _, row in df_merged.iterrows():
                variance_map[row['Interval'].strftime("%H:%M")] = row['Head_Variance']
                
            init_sla = np.average(df_merged['SLA'], weights=df_merged['Volume']) if df_merged['Volume'].sum() > 0 else df_merged['SLA'].mean()
            
            # Parse agents scheduled for this day
            df_day = df_sch_current[df_sch_current['Date'] == base_date_str]
            df_mkt = df_day[df_day['Scheduling Period'].str.contains(target_mkt, na=False, case=False)]
            
            shift_profiles = set()
            for _, row in df_mkt.iterrows():
                shift_ass = str(row.get('Shift Assignment', ''))
                if "Off" in shift_ass or "Time" in shift_ass: continue
                m = re.search(r'(\d{2}:\d{2}\s*[AP]M)\s*-', shift_ass)
                if not m: continue
                try:
                    st_str = datetime.strptime(m.group(1), "%I:%M %p").strftime("%H:%M")
                except: continue
                
                skill = "Phone & Chat"
                if "Phone" in shift_ass and "Chat" not in shift_ass: skill = "Phone"
                elif "Chat" in shift_ass and "Phone" not in shift_ass: skill = "Chat"
                
                shift_profiles.add((st_str, skill))
                
            for st_str, skill in shift_profiles:
                matching_agents = df_mkt[df_mkt['Shift Assignment'].astype(str).str.contains(st_str) & df_mkt['Shift Assignment'].astype(str).str.contains(skill.replace("&", ".*"))]
                max_agents = len(matching_agents)
                if max_agents == 0: continue
                
                allowable = 0
                after_sla = init_sla
                
                for attempt in range(1, max_agents + 1):
                    test_sch = df_sch_current.copy()
                    agents_to_remove = matching_agents.head(attempt)[self.emp_col].tolist()
                    test_sch = test_sch[~((test_sch['Date'] == base_date_str) & (test_sch[self.emp_col].isin(agents_to_remove)))]
                    
                    res_merged = self.core_math_engine(df_forecast, test_sch, target_markets, market_hours, d_str, d_str)
                    if not res_merged.empty:
                        sim_sla = np.average(res_merged['SLA'], weights=res_merged['Volume']) if res_merged['Volume'].sum() > 0 else res_merged['SLA'].mean()
                        if sim_sla >= 0.8:
                            allowable = attempt
                            after_sla = sim_sla
                        else:
                            break
                    else:
                        break
                        
                if allowable > 0:
                    results.append({
                        "Date": d_str,
                        "Shift Start Time": st_str,
                        "Skill": skill,
                        "Allowable Time Off (FTEs)": allowable,
                        "SLA Before": init_sla,
                        "SLA After": after_sla
                    })
                    
        # --- MACRO MODE UI RENDER ---
        for widget in self.to_header_frame.winfo_children(): widget.destroy()
        for widget in self.to_content_frame.winfo_children(): widget.destroy()
            
        if not results:
            ctk.CTkLabel(self.to_content_frame, text="No allowable time off (0 FTE) found for the selected dates without breaking SLA targets.", text_color="#64748B").pack(pady=20)
        else:
            col_widths = [130, 160, 120, 200, 120, 150]
            self.to_header_frame.configure(fg_color="#1E1E2F", corner_radius=6)
            headers = ["Date", "Shift Start Time", "Skill", "Allowable Time Off (FTEs)", "SLA Before", "SLA After (if taken)"]
            
            for col, text in enumerate(headers):
                wrapper = ctk.CTkFrame(self.to_header_frame, width=col_widths[col], height=30, fg_color="transparent")
                wrapper.pack(side="left", fill="y", padx=5)
                wrapper.pack_propagate(False)
                ctk.CTkLabel(wrapper, text=text, font=ctk.CTkFont(weight="bold", size=12), text_color="#FFFFFF").pack(anchor="w", pady=6, padx=5)
                
            def get_sla_color(sla_val):
                if sla_val < 0.70: return "#EF4444"
                elif sla_val < 0.80: return "#F59E0B"
                elif sla_val < 0.81: return "#22C55E"
                else: return "#059669"
                
            def get_sla_color(sla_val):
                if sla_val < 0.70: return "#EF4444"
                elif sla_val < 0.80: return "#F59E0B"
                elif sla_val < 0.81: return "#22C55E"
                else: return "#059669"
                
            last_date = None
            
            for i, r in enumerate(results):
                # --- NEW: DATE SEPARATOR ---
                curr_date = r["Date"]
                if last_date is not None and curr_date != last_date:
                    # Inject a visual gap between different days
                    spacer = ctk.CTkFrame(self.to_content_frame, height=20, fg_color="transparent")
                    spacer.pack(fill="x")
                last_date = curr_date

                bg_color = "#F8FAFC" if i % 2 == 0 else "#ffffff"
                row_frame = ctk.CTkFrame(self.to_content_frame, fg_color=bg_color, corner_radius=6, height=35)
                row_frame.pack(fill="x", pady=2, padx=2)
                row_frame.pack_propagate(False)
                
                def make_col(parent, width, txt, font_wt="normal", color="#0F172A"):
                    w = ctk.CTkFrame(parent, width=width, height=35, fg_color="transparent")
                    w.pack(side="left", fill="y", padx=5)
                    w.pack_propagate(False)
                    ctk.CTkLabel(w, text=txt, font=ctk.CTkFont(weight=font_wt, size=11), text_color=color).pack(anchor="w", side="left", padx=5, pady=6)
                
                make_col(row_frame, col_widths[0], r["Date"], "bold", "#1E293B")
                make_col(row_frame, col_widths[1], r["Shift Start Time"], "normal", "#334155")
                make_col(row_frame, col_widths[2], r["Skill"], "normal", "#334155")
                
                # Make the allowable FTE pop
                w3 = ctk.CTkFrame(row_frame, width=col_widths[3], height=35, fg_color="transparent")
                w3.pack(side="left", fill="y", padx=5)
                w3.pack_propagate(False)
                pill = ctk.CTkFrame(w3, fg_color="#E0E7FF", corner_radius=4)
                pill.pack(anchor="w", side="left", padx=5, pady=6)
                ctk.CTkLabel(pill, text=f"{r['Allowable Time Off (FTEs)']} FTE", text_color="#1E40AF", font=ctk.CTkFont(weight="bold", size=11)).pack(padx=10, pady=2)
                
                # 4-Tier Colors
                make_col(row_frame, col_widths[4], f"{r['SLA Before'] * 100:.1f}%", "bold", get_sla_color(r['SLA Before']))
                make_col(row_frame, col_widths[5], f"{r['SLA After'] * 100:.1f}%", "bold", get_sla_color(r['SLA After']))
                
        self.lbl_to_progress.configure(text="Macro Capacity Planner completed.")

    def run_to_micro(self):
        self.lbl_to_progress.configure(text="Running Agent Request Simulator...")
        target_mkt = self.opt_to_market.get()
        start_date = self.opt_to_start.get()
        end_date = self.opt_to_end.get()
        fct = self.fct_path.get()
        agent = self.opt_to_agent.get()
        
        if not hasattr(self, 'df_sch_raw') or getattr(self, 'df_sch_raw', None) is None or getattr(self, 'df_sch_raw').empty:
            self.lbl_to_progress.configure(text="Error: Schedule not loaded")
            return
            
        if agent == "None":
            self.lbl_to_progress.configure(text="Error: No agent selected")
            return
            
        market_hours = {}
        for mkt, vars in self.market_vars.items():
            market_hours[mkt] = {
                "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                "weekend": (vars["we_o"].get(), vars["we_c"].get())
            }
            
        df_forecast = self.parse_fct(fct)
        df_sch_current = self.df_sch_raw.copy()
        target_markets = [target_mkt]
        
        tb_dates = []
        d1 = datetime.strptime(start_date, "%Y-%m-%d")
        d2 = datetime.strptime(end_date, "%Y-%m-%d")
        curr = d1
        while curr <= d2:
            tb_dates.append(curr.strftime("%Y-%m-%d"))
            curr += timedelta(days=1)
            
        emp_col = self.emp_col
        df_sch_sim = df_sch_current.copy()
        
        for d_str in tb_dates:
            dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
            base_date_str = dt_obj.strftime("%m/%d/%Y")
            
            # Explicitly match the new UI's string fallback
            to_type = self.micro_grid_vars[d_str].get() if d_str in getattr(self, 'micro_grid_vars', {}) else "Working (No Time Off)"
            if to_type == "Working (No Time Off)": continue
            
            agent_day = df_sch_sim[(df_sch_sim['Date'] == base_date_str) & (df_sch_sim[emp_col] == agent)]
            if agent_day.empty: continue
            
            shift_ass = str(agent_day.iloc[0].get('Shift Assignment', ''))
            if "Off" in shift_ass or "Time" in shift_ass: continue
            
            times = re.findall(r'\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M', shift_ass)
            if len(times) != 2: continue
            
            try:
                st_dt = datetime.strptime(times[0], '%m/%d/%Y %I:%M %p')
                end_dt = datetime.strptime(times[1], '%m/%d/%Y %I:%M %p')
            except: continue
            
            skill_lower = shift_ass.lower()
            skill = "Phone & Chat"
            if "phone" in skill_lower and "chat" not in skill_lower: skill = "Phone"
            elif "chat" in skill_lower and "phone" not in skill_lower: skill = "Chat"
            elif "email" in skill_lower: skill = "Email"
            
            if to_type == "Full Day":
                df_sch_sim = df_sch_sim[~((df_sch_sim['Date'] == base_date_str) & (df_sch_sim[emp_col] == agent))]
            elif to_type == "1st Half":
                new_st = st_dt + timedelta(hours=5)
                b2_s = st_dt + timedelta(hours=7.5)
                b2_e = b2_s + timedelta(minutes=15)
                
                start_str = f"{base_date_str} {new_st.strftime('%I:%M %p')}"
                end_str = f"{base_date_str} {end_dt.strftime('%I:%M %p')}"
                new_shift = f"{start_str} - {end_str} {skill}"
                new_events = f"Break {base_date_str} {b2_s.strftime('%I:%M %p')} - {base_date_str} {b2_e.strftime('%I:%M %p')}"
                
                idx = df_sch_sim.index[(df_sch_sim['Date'] == base_date_str) & (df_sch_sim[emp_col] == agent)][0]
                df_sch_sim.at[idx, 'Shift Assignment'] = new_shift
                df_sch_sim.at[idx, 'Shift Events'] = new_events
            elif to_type == "2nd Half":
                new_end = st_dt + timedelta(hours=4)
                b1_s = st_dt + timedelta(hours=1.5)
                b1_e = b1_s + timedelta(minutes=15)
                
                start_str = f"{base_date_str} {st_dt.strftime('%I:%M %p')}"
                end_str = f"{base_date_str} {new_end.strftime('%I:%M %p')}"
                new_shift = f"{start_str} - {end_str} {skill}"
                new_events = f"Break {base_date_str} {b1_s.strftime('%I:%M %p')} - {base_date_str} {b1_e.strftime('%I:%M %p')}"
                
                idx = df_sch_sim.index[(df_sch_sim['Date'] == base_date_str) & (df_sch_sim[emp_col] == agent)][0]
                df_sch_sim.at[idx, 'Shift Assignment'] = new_shift
                df_sch_sim.at[idx, 'Shift Events'] = new_events

        # --- MICRO MODE UI RENDER ---
        for widget in self.to_header_frame.winfo_children(): widget.destroy()
        for widget in self.to_content_frame.winfo_children(): widget.destroy()
            
        col_widths = [180, 200, 200, 200]
        self.to_header_frame.configure(fg_color="#1E1E2F", corner_radius=6)
        headers = ["Date", "Original SLA (Before Request)", "Projected SLA (After Request)", "Net Impact"]
        
        for col, text in enumerate(headers):
            wrapper = ctk.CTkFrame(self.to_header_frame, width=col_widths[col], height=30, fg_color="transparent")
            wrapper.pack(side="left", fill="y", padx=5)
            wrapper.pack_propagate(False)
            ctk.CTkLabel(wrapper, text=text, font=ctk.CTkFont(weight="bold", size=12), text_color="#FFFFFF").pack(anchor="w", pady=6, padx=5)
            
        def get_sla_color(sla_val):
            if sla_val < 0.70: return "#EF4444"
            elif sla_val < 0.80: return "#F59E0B"
            elif sla_val < 0.81: return "#22C55E"
            else: return "#059669"
            
        for i, d_str in enumerate(tb_dates):
            df_base = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, d_str, d_str)
            df_sim = self.core_math_engine(df_forecast, df_sch_sim, target_markets, market_hours, d_str, d_str)
            
            base_sla = 0.0
            if not df_base.empty:
                base_sla = np.average(df_base['SLA'], weights=df_base['Volume']) if df_base['Volume'].sum() > 0 else df_base['SLA'].mean()
                
            sim_sla = 0.0
            if not df_sim.empty:
                sim_sla = np.average(df_sim['SLA'], weights=df_sim['Volume']) if df_sim['Volume'].sum() > 0 else df_sim['SLA'].mean()
                
            bg_color = "#F8FAFC" if i % 2 == 0 else "#ffffff"
            row_frame = ctk.CTkFrame(self.to_content_frame, fg_color=bg_color, corner_radius=6, height=35)
            row_frame.pack(fill="x", pady=2, padx=2)
            row_frame.pack_propagate(False)
            
            def make_col(parent, width, txt, font_wt="normal", color="#0F172A"):
                w = ctk.CTkFrame(parent, width=width, height=35, fg_color="transparent")
                w.pack(side="left", fill="y", padx=5)
                w.pack_propagate(False)
                ctk.CTkLabel(w, text=txt, font=ctk.CTkFont(weight=font_wt, size=11), text_color=color).pack(anchor="w", side="left", padx=5, pady=6)
                
            make_col(row_frame, col_widths[0], d_str, "bold", "#1E293B")
            make_col(row_frame, col_widths[1], f"{base_sla * 100:.1f}%", "bold", get_sla_color(base_sla))
            make_col(row_frame, col_widths[2], f"{sim_sla * 100:.1f}%", "bold", get_sla_color(sim_sla))
            
            diff = sim_sla - base_sla
            diff_color = "#2563EB" if diff > 0 else ("#EF4444" if diff < 0 else "#94A3B8")
            diff_text = f"{diff*100:+.1f}%"
            make_col(row_frame, col_widths[3], diff_text, "bold", diff_color)

        self.lbl_to_progress.configure(text="Agent Request Simulator completed.")

    def load_fct(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls")])
        if file_path:
            self.fct_path.set(file_path)
            # Safely update the new clean status label
            if hasattr(self, 'fct_status'): 
                self.fct_status.set("✅ Forecast Loaded")

    def load_sch(self):
        file_paths = filedialog.askopenfilenames(filetypes=[("Text/CSV Files", "*.txt *.csv")])
        if file_paths:
            self.sch_paths = list(file_paths)
            # Safely update the new clean status label
            if hasattr(self, 'sch_status'): 
                self.sch_status.set(f"✅ {len(self.sch_paths)} Schedules Loaded")
            try:
                dfs_sch = []
                for sp in self.sch_paths:
                    dfs_sch.append(self.parse_verint_schedule(sp))
                self.df_sch_raw = pd.concat(dfs_sch, ignore_index=True)
                
                self.update_date_menus()
                self.populate_tb_dropdowns()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to extract dates: {str(e)}")

    def extract_unique_dates(self):
        if not hasattr(self, 'df_sch_raw') or self.df_sch_raw.empty:
            return []
        
        unique_dates = set()
        for d_str in self.df_sch_raw['Date'].unique():
            if pd.isna(d_str): continue
            try:
                dt = datetime.strptime(str(d_str), '%m/%d/%Y')
                unique_dates.add(dt.strftime('%Y-%m-%d'))
            except:
                pass
        return sorted(list(unique_dates))

    def update_date_menus(self):
        dates = self.extract_unique_dates()
        if dates:
            # 1. Main Dashboard Dates (Safely locking the command)
            self.opt_date_start.configure(values=dates, command=self.on_main_start_change)
            self.opt_date_start.set(dates[0])
            self.on_main_start_change(dates[0])

            # 2. TB Optimizer Dates (Restored)
            if hasattr(self, 'opt_tb_start'):
                self.opt_tb_start.configure(values=dates)
                self.opt_tb_start.set(dates[0])
                self.opt_tb_end.configure(values=dates)
                self.opt_tb_end.set(dates[min(len(dates)-1, 6)])
        
            # 3. NH Recommender Dates
            if hasattr(self, 'opt_nh_start'):
                mondays = [d for d in dates if datetime.strptime(d, "%Y-%m-%d").weekday() == 0]
                if not mondays: 
                    mondays = dates # Fallback to all dates if no Mondays found in data
                self.opt_nh_start.configure(values=mondays)
                self.opt_nh_start.set(mondays[0])
                self.on_nh_start_change(mondays[0])
        
            if hasattr(self, 'opt_nh_market') and hasattr(self, 'market_vars'):
                markets = list(self.market_vars.keys())
                if markets:
                    self.opt_nh_market.configure(values=markets)
                    self.opt_nh_market.set(markets[0])
            
            # 4. SC Simulator Dates
            if hasattr(self, 'opt_sc_start'):
                mondays = [d for d in dates if datetime.strptime(d, "%Y-%m-%d").weekday() == 0]
                if not mondays: 
                    mondays = dates
                self.opt_sc_start.configure(values=mondays)
                self.opt_sc_start.set(mondays[0])
                self.on_sc_start_change(mondays[0])
                
            if hasattr(self, 'opt_sc_market') and hasattr(self, 'market_vars'):
                markets = list(self.market_vars.keys())
                if markets:
                    self.opt_sc_market.configure(values=markets)
                    self.opt_sc_market.set(markets[0])

            # 5. TO Recommender Dates
            if hasattr(self, 'opt_to_start'):
                self.to_dates = dates
                self.opt_to_start.configure(values=dates)
                self.opt_to_start.set(dates[0])
                self.opt_to_end.configure(values=dates)
                self.opt_to_end.set(dates[min(len(dates)-1, 6)])
                
            if hasattr(self, 'opt_to_market') and hasattr(self, 'market_vars'):
                markets = list(self.market_vars.keys())
                if markets:
                    self.opt_to_market.configure(values=markets)
                    self.opt_to_market.set(markets[0])
                    
            # 6. Shift Optimizer Dates
            if hasattr(self, 'opt_opt_start'):
                mondays = [d for d in dates if datetime.strptime(d, "%Y-%m-%d").weekday() == 0]
                if not mondays: 
                    mondays = dates
                self.opt_opt_start.configure(values=mondays)
                self.opt_opt_start.set(mondays[0])
                self.on_opt_start_change(mondays[0])
                
            if hasattr(self, 'opt_opt_market') and hasattr(self, 'market_vars'):
                markets = list(self.market_vars.keys())
                if markets:
                    self.opt_opt_market.configure(values=markets)
                    self.opt_opt_market.set(markets[0])

            # 7. OT Recommender Dates
            if hasattr(self, 'ot_start'):
                self.ot_start.configure(values=dates)
                self.ot_start.set(dates[0])
                self.ot_end.configure(values=dates)
                self.ot_end.set(dates[min(len(dates)-1, 6)])
                
            if hasattr(self, 'ot_market') and hasattr(self, 'market_vars'):
                markets = list(self.market_vars.keys())
                if markets:
                    self.ot_market.configure(values=markets)
                    self.ot_market.set(markets[0])

    def on_main_start_change(self, start_date_str):
        try:
            st = datetime.strptime(start_date_str, "%Y-%m-%d")
            end = st + timedelta(days=6)
            end_str = end.strftime("%Y-%m-%d")
            self.opt_date_end.configure(values=[end_str])
            self.opt_date_end.set(end_str)
        except Exception:
            pass
        
    def on_tb_start_change(self, start_date_str):
        dates = self.extract_unique_dates()
        if dates and start_date_str in dates:
            # Find where the chosen start date is in the list
            idx = dates.index(start_date_str)
            # Create a list of only valid dates (dates after the start date)
            valid_end_dates = dates[idx:]
            
            # Update the End Date dropdown with ONLY valid future dates
            self.opt_tb_end.configure(values=valid_end_dates)
            
            # Auto-select +6 days (7-day range) if possible, otherwise pick the last available date
            target_idx = min(6, len(valid_end_dates) - 1)
            self.opt_tb_end.set(valid_end_dates[target_idx])
        
    def on_nh_start_change(self, start_date_str):
        # Calculate exactly 6 days after start_date_str
        try:
            st = datetime.strptime(start_date_str, "%Y-%m-%d")
            end = st + timedelta(days=6)
            end_str = end.strftime("%Y-%m-%d")
            # If we want we can check if it's in dates, but we can also just set it visually
            self.opt_nh_end.configure(values=[end_str])
            self.opt_nh_end.set(end_str)
        except Exception:
            pass

    def on_sc_start_change(self, start_date_str):
        try:
            st = datetime.strptime(start_date_str, "%Y-%m-%d")
            end = st + timedelta(days=6)
            end_str = end.strftime("%Y-%m-%d")
            self.opt_sc_end.configure(values=[end_str])
            self.opt_sc_end.set(end_str)
        except Exception:
            pass

    def populate_tb_dropdowns(self):
        if not hasattr(self, 'df_sch_raw') or self.df_sch_raw.empty:
            return
        
        self.emp_col = next((c for c in ['Employee Name', 'Name', 'Agent'] if c in self.df_sch_raw.columns), None)
        self.sup_col = next((c for c in ['Supervisor', 'Manager', 'Team'] if c in self.df_sch_raw.columns), None)

        if not self.emp_col: return

        if self.sup_col:
            sups = ["All"] + sorted([str(s) for s in self.df_sch_raw[self.sup_col].dropna().unique() if str(s).strip()])
            self.opt_tb_supervisor.configure(values=sups)
            self.opt_tb_supervisor.set("All")
        
        # Clear existing
        for widget in self.agent_list_frame.winfo_children():
            widget.destroy()
            
        self.agent_checkboxes = {}
        self.agent_widgets = {} 
        self.agent_supervisors = {} 
        
        # Select All checkbox
        self.var_select_all = ctk.BooleanVar(value=False)
        self.cb_all = ctk.CTkCheckBox(self.agent_list_frame, text="Select All (Visible)", variable=self.var_select_all, command=self.on_select_all_agents, text_color="#1E40AF", font=ctk.CTkFont(weight="bold"))
        self.cb_all.pack(anchor="w", pady=(0, 10))

        # Get unique agents safely
        df_unique = self.df_sch_raw.drop_duplicates(subset=[self.emp_col])
        agents = sorted([str(a) for a in df_unique[self.emp_col].dropna() if str(a).strip()])
        
        for ag in agents:
         var = ctk.BooleanVar(value=False)
         # Added command=self.update_selected_count to keep counter live
         cb = ctk.CTkCheckBox(self.agent_list_frame, text=ag, variable=var, text_color="#334155", command=self.update_selected_count)
         cb.pack(anchor="w", pady=2)
         self.agent_checkboxes[ag] = var
         self.agent_widgets[ag] = cb
         if self.sup_col:
            
            if self.sup_col:
                sup = df_unique[df_unique[self.emp_col] == ag][self.sup_col].iloc[0]
                self.agent_supervisors[ag] = str(sup) if pd.notna(sup) else ""
            else:
                self.agent_supervisors[ag] = ""
                
        self.filter_tb_agents()

    def filter_tb_agents(self, event=None):
        if not hasattr(self, 'agent_widgets'): return
        
        search_term = self.entry_tb_search.get().lower() if hasattr(self, 'entry_tb_search') else ""
        selected_sup = self.opt_tb_supervisor.get()
        
        for ag, cb in self.agent_widgets.items():
            sup_match = (selected_sup == "All") or (self.agent_supervisors.get(ag) == selected_sup)
            search_match = (search_term in ag.lower())
            
            if sup_match and search_match:
                cb.pack(anchor="w", pady=2)
            else:
                # Hide the widget, but keep its checked state in memory!
                cb.pack_forget()

    def on_select_all_agents(self):
        val = self.var_select_all.get()
        for ag, cb in self.agent_widgets.items():
            # Only tick boxes that are currently visible
            if cb.winfo_ismapped(): 
                self.agent_checkboxes[ag].set(val)
                self.update_selected_count()
    
    def update_selected_count(self):
        count = sum(1 for var in self.agent_checkboxes.values() if var.get())
        if hasattr(self, 'lbl_selected_count'):
            self.lbl_selected_count.configure(text=f"{count} agent{'s' if count != 1 else ''} selected")

    def clear_agent_selections(self):
        for var in self.agent_checkboxes.values():
            var.set(False)
        if hasattr(self, 'var_select_all'):
            self.var_select_all.set(False)
        self.update_selected_count()

    def run_tb_fast_thread(self):
        self._run_tb_optimizer(mode="fast")

    def run_tb_deep_thread(self):
        self._run_tb_optimizer(mode="deep")

    def _run_tb_optimizer(self, mode="deep"):
        self.lbl_progress.configure(text=f"Starting {mode.upper()} simulation...")
        fct = self.fct_path.get()
        if not hasattr(self, 'df_sch_raw') or getattr(self, 'df_sch_raw', None) is None or getattr(self, 'df_sch_raw').empty:
            self.lbl_progress.configure(text="")
            messagebox.showwarning("Warning", "Please load schedule file(s) first.")
            return
            
        start_tb = self.opt_tb_start.get()
        end_tb = self.opt_tb_end.get()
        if start_tb == "-" or end_tb == "-":
            self.lbl_progress.configure(text="")
            messagebox.showwarning("Warning", "Please select valid TB date range.")
            return

        start_dt = datetime.strptime(start_tb, "%Y-%m-%d")
        end_dt = datetime.strptime(end_tb, "%Y-%m-%d")
        if (end_dt - start_dt).days < 0:
            self.lbl_progress.configure(text="")
            messagebox.showerror("Error", "Start Date must be before or equal to End Date.")
            return

        selected_agents = [ag for ag, var in self.agent_checkboxes.items() if var.get()]
        if not selected_agents:
            self.lbl_progress.configure(text="")
            messagebox.showwarning("Warning", "Please select at least one agent to pull offline.")
            return
            
        emp_col = self.emp_col
        df_sch_raw = self.df_sch_raw.copy()
        agent_schedules = df_sch_raw[df_sch_raw[emp_col].isin(selected_agents)]
        target_markets = []
        for m in self.market_vars.keys():
            if agent_schedules['Scheduling Period'].str.contains(m, na=False, case=False).any():
                target_markets.append(m)
                
        if not target_markets:
            self.lbl_progress.configure(text="")
            messagebox.showwarning("Warning", "Could not detect any valid markets for the selected agents in the schedule.")
            return

        market_hours = {}
        for mkt, vars in self.market_vars.items():
            market_hours[mkt] = {
                "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                "weekend": (vars["we_o"].get(), vars["we_c"].get())
            }

        df_forecast = self.parse_fct(fct)

        tb_dates = []
        curr = start_dt
        while curr <= end_dt:
            tb_dates.append(curr.strftime("%Y-%m-%d"))
            curr += timedelta(days=1)

        results = []
        
        # Calculate daily baselines to avoid repeated full calculation
        for i, d_str in enumerate(tb_dates):
            self.lbl_progress.configure(text=f"Analyzing {d_str} ({i+1}/{len(tb_dates)})...")
            df_merged_init = self.core_math_engine(df_forecast, df_sch_raw, target_markets, market_hours, d_str, d_str)
            if df_merged_init.empty:
                continue

            init_sla = np.average(df_merged_init['SLA'], weights=df_merged_init['Volume']) if df_merged_init['Volume'].sum() > 0 else df_merged_init['SLA'].mean()

            # Now modify schedule: check selected agents
            try:
                emp_col = self.emp_col
                date_mask = df_sch_raw['Date'].apply(lambda x: datetime.strptime(str(x), '%m/%d/%Y').strftime('%Y-%m-%d') if pd.notna(x) else "") == d_str
                agent_mask = df_sch_raw[emp_col].isin(selected_agents)
                
                # Count scheduled
                active_mask = date_mask & agent_mask & df_sch_raw['Shift Assignment'].notna() & (~df_sch_raw['Shift Assignment'].str.lower().isin(['off', '']))
                scheduled_count = active_mask.sum()

                # Simulate pulling offline
                df_sch_mod = df_sch_raw.copy()
                df_sch_mod.loc[active_mask, 'Shift Assignment'] = 'OFF'

                df_merged_mod = self.core_math_engine(df_forecast, df_sch_mod, target_markets, market_hours, d_str, d_str)
                mod_sla = np.average(df_merged_mod['SLA'], weights=df_merged_mod['Volume']) if df_merged_mod['Volume'].sum() > 0 else df_merged_mod['SLA'].mean()
                
                backfill_shifts = []
                target_sla = 0.80

                # Iterative Greedy Backfill Solver
                if mod_sla < target_sla:
                    df_sch_current = df_sch_mod.copy()
                    current_sla = mod_sla
                    
                    dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
                    base_date_str = dt_obj.strftime("%m/%d/%Y")
                    is_weekend = dt_obj.weekday() >= 5
                    open_str, close_str = market_hours[target_markets[0]]["weekend"] if is_weekend else market_hours[target_markets[0]]["weekday"]
                    
                    def parse_mnts(t_str):
                        parts = t_str.split(':')
                        return int(parts[0]) * 60 + int(parts[1])
                        
                    open_mins = parse_mnts(open_str)
                    close_mins = parse_mnts(close_str)
                    if close_mins <= open_mins: close_mins += 24*60
                    
                    if mode == "deep":
                        shift_starts = []
                        for h in range(6, 18):  # Business hours 06:00 to 17:30
                            shift_starts.append(f"{h:02d}:00")
                            shift_starts.append(f"{h:02d}:30")
                            
                        for _ in range(50):
                            if current_sla >= target_sla:
                                break
                                
                            best_sla = -1
                            best_start = None
                            best_dummy_row = None
                            
                            for st_time in shift_starts:
                                st_dt = datetime.strptime(st_time, "%H:%M")
                                end_dt = st_dt + timedelta(hours=9)
                                
                                st_mins = st_dt.hour * 60 + st_dt.minute
                                end_mins = st_mins + 9 * 60
                                if st_mins < open_mins or end_mins > close_mins:
                                    continue
                                
                                start_str = f"{base_date_str} {st_dt.strftime('%I:%M %p')}"
                                end_str = f"{base_date_str} {end_dt.strftime('%I:%M %p')}"
                                
                                shift_assign_str = f"{start_str} - {end_str} Phone & Chat"
                                
                                b1_s = st_dt + timedelta(hours=1.5)
                                b1_e = b1_s + timedelta(minutes=15)
                                l_s = st_dt + timedelta(hours=3.5)
                                l_e = l_s + timedelta(hours=1)
                                b2_s = st_dt + timedelta(hours=7.5)
                                b2_e = b2_s + timedelta(minutes=15)
                                
                                events_str = f"Break {base_date_str} {b1_s.strftime('%I:%M %p')} - {base_date_str} {b1_e.strftime('%I:%M %p')} ; Lunch {base_date_str} {l_s.strftime('%I:%M %p')} - {base_date_str} {l_e.strftime('%I:%M %p')} ; Break {base_date_str} {b2_s.strftime('%I:%M %p')} - {base_date_str} {b2_e.strftime('%I:%M %p')}"
                                
                                dummy_row = pd.DataFrame([{
                                    "Date": base_date_str,
                                    "Scheduling Period": target_markets[0],
                                    "Shift Assignment": shift_assign_str,
                                    "Shift Events": events_str,
                                    self.emp_col: f"Backfill_{len(backfill_shifts)}"
                                }])
                                
                                df_test = pd.concat([df_sch_current, dummy_row], ignore_index=True)
                                df_test_merged = self.core_math_engine(df_forecast, df_test, target_markets, market_hours, d_str, d_str)
                                test_sla = np.average(df_test_merged['SLA'], weights=df_test_merged['Volume']) if df_test_merged['Volume'].sum() > 0 else df_test_merged['SLA'].mean()
                                
                                if test_sla > best_sla:
                                    best_sla = test_sla
                                    best_start = st_time
                                    best_dummy_row = dummy_row
                                    
                            if best_start is None or best_sla <= current_sla + 0.0001:
                                break
                                
                            df_sch_current = pd.concat([df_sch_current, best_dummy_row], ignore_index=True)
                            end_time_str = (datetime.strptime(best_start, "%H:%M") + timedelta(hours=9)).strftime("%H:%M")
                            backfill_shifts.append(f"{best_start}-{end_time_str} (Phone & Chat)")
                            current_sla = best_sla
                    elif mode == "fast":
                        df_deficit = df_merged_mod.groupby('Interval')['Head_Variance'].sum()
                        if not df_deficit.empty:
                            intervals = df_deficit.index
                            deficit_array = df_deficit.values.copy()
                            
                            shift_len = 36
                            shift_profile = np.ones(shift_len)
                            shift_profile[6] = 0
                            shift_profile[14:18] = 0
                            shift_profile[30] = 0
                            
                            if len(intervals) > shift_len:
                                for _ in range(50):
                                    if current_sla >= target_sla:
                                        break
                                        
                                    best_reduction = 0
                                    best_start_idx = 0
                                    best_start = None
                                    
                                    for start_idx in range(len(intervals) - shift_len + 1):
                                        st_time_obj = intervals[start_idx]
                                        if st_time_obj.minute not in [0, 30]:
                                            continue
                                            
                                        st_mins = st_time_obj.hour * 60 + st_time_obj.minute
                                        end_mins = st_mins + 9 * 60
                                        if st_mins < open_mins or end_mins > close_mins:
                                            continue
                                            
                                        slice_def = deficit_array[start_idx:start_idx+shift_len]
                                        covered = np.minimum(np.maximum(-slice_def, 0), shift_profile)
                                        reduction = covered.sum()
                                        
                                        if reduction > best_reduction:
                                            best_reduction = reduction
                                            best_start_idx = start_idx
                                            best_start = intervals[start_idx].strftime("%H:%M")
                                            
                                    if best_reduction > 1.0:
                                        deficit_array[best_start_idx:best_start_idx+shift_len] += shift_profile
                                        
                                        st_dt = datetime.strptime(best_start, "%H:%M")
                                        end_dt = st_dt + timedelta(hours=9)
                                        start_str = f"{base_date_str} {st_dt.strftime('%I:%M %p')}"
                                        end_str = f"{base_date_str} {end_dt.strftime('%I:%M %p')}"
                                        shift_assign_str = f"{start_str} - {end_str} Phone & Chat"
                                        
                                        b1_s = st_dt + timedelta(hours=1.5)
                                        b1_e = b1_s + timedelta(minutes=15)
                                        l_s = st_dt + timedelta(hours=3.5)
                                        l_e = l_s + timedelta(hours=1)
                                        b2_s = st_dt + timedelta(hours=7.5)
                                        b2_e = b2_s + timedelta(minutes=15)
                                        events_str = f"Break {base_date_str} {b1_s.strftime('%I:%M %p')} - {base_date_str} {b1_e.strftime('%I:%M %p')} ; Lunch {base_date_str} {l_s.strftime('%I:%M %p')} - {base_date_str} {l_e.strftime('%I:%M %p')} ; Break {base_date_str} {b2_s.strftime('%I:%M %p')} - {base_date_str} {b2_e.strftime('%I:%M %p')}"
                                        
                                        dummy_row = pd.DataFrame([{
                                            "Date": base_date_str,
                                            "Scheduling Period": target_markets[0],
                                            "Shift Assignment": shift_assign_str,
                                            "Shift Events": events_str,
                                            self.emp_col: f"Backfill_{len(backfill_shifts)}"
                                        }])
                                        df_sch_current = pd.concat([df_sch_current, dummy_row], ignore_index=True)
                                        backfill_shifts.append(f"{best_start}-{end_dt.strftime('%H:%M')} (Phone & Chat)")
                                        
                                        df_test_merged = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, d_str, d_str)
                                        current_sla = np.average(df_test_merged['SLA'], weights=df_test_merged['Volume']) if df_test_merged['Volume'].sum() > 0 else df_test_merged['SLA'].mean()
                                    else:
                                        break
                        
                    from collections import Counter
                    counts = Counter(backfill_shifts)
                    backfill_shifts = [f"{v}x {k}" for k, v in counts.items()]
                
                results.append({
                    "Date": d_str,
                    "Scheduled": scheduled_count,
                    "Init SLA": init_sla,
                    "Post-TB SLA": current_sla if mod_sla < target_sla else mod_sla,
                    "Backfills": ", ".join(backfill_shifts) if backfill_shifts else "None Required"
                })

            except Exception as e:
                print("Error processing", d_str, ":", e)

        # Sort by Post-TB SLA descending (least impact)
        results.sort(key=lambda x: x["Post-TB SLA"], reverse=True)
        top_3 = results[:3]

        # Update table
        for widget in self.tb_table_frame.winfo_children():
            widget.destroy()

        if not top_3:
            ctk.CTkLabel(self.tb_table_frame, text="No data available for selected range.", text_color="#94A3B8").pack(pady=20)
            return

        headers = ["Rank", "Recommended Date", "Agents Scheduled", "Initial SLA", "Post-TB SLA", "Recommended Backfills"]
        for col, text in enumerate(headers):
            ctk.CTkLabel(self.tb_table_frame, text=text, font=ctk.CTkFont(weight="bold", size=13), text_color="#64748B").grid(row=0, column=col, padx=15, pady=(5, 15), sticky="w")

        for row, res in enumerate(top_3):
            # Rank Badge
            rank_frame = ctk.CTkFrame(self.tb_table_frame, fg_color="#E0E7FF" if row == 0 else "#F1F5F9", corner_radius=4)
            rank_frame.grid(row=row+1, column=0, padx=15, pady=8, sticky="w")
            ctk.CTkLabel(rank_frame, text=f"#{row+1}", font=ctk.CTkFont(weight="bold"), text_color="#1E40AF" if row == 0 else "#475569").pack(padx=10, pady=2)
            
            ctk.CTkLabel(self.tb_table_frame, text=res["Date"], font=ctk.CTkFont(weight="bold"), text_color="#0F172A").grid(row=row+1, column=1, padx=15, pady=8, sticky="w")
            ctk.CTkLabel(self.tb_table_frame, text=str(res["Scheduled"]), text_color="#334155").grid(row=row+1, column=2, padx=15, pady=8, sticky="w")
            
            ctk.CTkLabel(self.tb_table_frame, text=f"{res['Init SLA']*100:.1f}%", text_color="#334155").grid(row=row+1, column=3, padx=15, pady=8, sticky="w")
            
            post_color = "#065F46" if res["Post-TB SLA"] >= 0.8 else "#991B1B"
            ctk.CTkLabel(self.tb_table_frame, text=f"{res['Post-TB SLA']*100:.1f}%", font=ctk.CTkFont(weight="bold"), text_color=post_color).grid(row=row+1, column=4, padx=15, pady=8, sticky="w")
            
            # Format the Backfills into beautiful, prominent cards
            raw_backfills = res["Backfills"]
            
            # Create a localized cell container to hold the badge
            cell_container = ctk.CTkFrame(self.tb_table_frame, fg_color="transparent")
            cell_container.grid(row=row+1, column=5, padx=15, pady=8, sticky="w")
            
            if raw_backfills != "None Required":
                fmt_backfills = "• " + raw_backfills.replace(", ", "\n• ")
                # Give it a striking soft blue background pill container
                backfill_card = ctk.CTkFrame(cell_container, fg_color="#F8FAFC", corner_radius=6, border_width=1, border_color="#E2E8F0")
                backfill_card.pack(fill="x", expand=True, padx=2, pady=2)
                
                ctk.CTkLabel(backfill_card, text=fmt_backfills, text_color="#1E1E2F", font=ctk.CTkFont(size=13, weight="bold"), justify="left").pack(padx=14, pady=10)
            else:
                # Green success state for no backfills needed
                success_card = ctk.CTkFrame(cell_container, fg_color="#D1FAE5", corner_radius=6)
                success_card.pack(padx=2, pady=2)
                ctk.CTkLabel(success_card, text="✅ No Backfills Required", text_color="#065F46", font=ctk.CTkFont(size=12, weight="bold")).pack(padx=12, pady=6)
            
        self.lbl_progress.configure(text=f"Optimization completed ({mode.upper()}).")

    def run_nh_thread(self, mode="deep"):
        self.lbl_nh_progress.configure(text=f"Starting New Hire Recommender ({mode.upper()})...")
        try:
            num_hires = int(self.entry_nh_count.get())
        except ValueError:
            messagebox.showwarning("Warning", "Please enter a valid integer for number of new hires.")
            self.lbl_nh_progress.configure(text="")
            return

        target_mkt = self.opt_nh_market.get()
        if target_mkt == "None":
            messagebox.showwarning("Warning", "Please select a target market.")
            self.lbl_nh_progress.configure(text="")
            return

        start_nh = self.opt_nh_start.get()
        end_nh = self.opt_nh_end.get()
        if start_nh == "-" or end_nh == "-":
            messagebox.showwarning("Warning", "Please select a valid NH date range.")
            self.lbl_nh_progress.configure(text="")
            return

        fct = self.fct_path.get()
        if not hasattr(self, 'df_sch_raw') or getattr(self, 'df_sch_raw', None) is None or getattr(self, 'df_sch_raw').empty:
            messagebox.showwarning("Warning", "Please load schedule and forecast files first.")
            self.lbl_nh_progress.configure(text="")
            return

        market_hours = {}
        for mkt, vars in self.market_vars.items():
            market_hours[mkt] = {
                "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                "weekend": (vars["we_o"].get(), vars["we_c"].get())
            }
            
        df_forecast = self.parse_fct(fct)
        df_sch_current = self.df_sch_raw.copy()
        
        target_markets = [target_mkt]
        nh_results = []
        
        tb_dates = []
        start_dt = datetime.strptime(start_nh, "%Y-%m-%d")
        curr = start_dt
        for _ in range(7):
            tb_dates.append(curr.strftime("%Y-%m-%d"))
            curr += timedelta(days=1)
            
        # Initial baseline
        init_slas = []
        init_vols = []
        for d_str in tb_dates:
            df_merged = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, d_str, d_str)
            if not df_merged.empty:
                init_slas.append(np.average(df_merged['SLA'], weights=df_merged['Volume']) if df_merged['Volume'].sum() > 0 else df_merged['SLA'].mean())
                init_vols.append(df_merged['Volume'].sum())
                
        if sum(init_vols) > 0:
            init_overall_sla = np.average(init_slas, weights=init_vols)
        else:
            init_overall_sla = np.mean(init_slas) if init_slas else 0
            
        original_overall_sla = init_overall_sla
        original_daily_slas = init_slas.copy()
            
        shift_starts = []
        for h in range(6, 18):
            shift_starts.append(f"{h:02d}:00")
            shift_starts.append(f"{h:02d}:30")
            
        off_pairs = [(0,1), (1,2), (2,3), (3,4), (4,5), (5,6), (6,0)] # 0 is Monday
        
        for nh_idx in range(num_hires):
            self.lbl_nh_progress.configure(text=f"Evaluating NH {nh_idx + 1} / {num_hires}...")
            best_lift = -float('inf')
            best_dummy_rows = None
            best_desc = None
            best_overall_sla = init_overall_sla
            
            # Pre-calculate deficit for Fast mode
            if mode == "fast":
                deficit_map = {}
                for d_str in tb_dates:
                    df_merged = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, d_str, d_str)
                    if not df_merged.empty:
                        for _, row in df_merged.iterrows():
                            time_str = row['Interval'].strftime("%H:%M")
                            deficit_map[(d_str, time_str)] = deficit_map.get((d_str, time_str), 0) + row['Head_Variance']
                            
            for st_time in shift_starts:
                st_dt = datetime.strptime(st_time, "%H:%M")
                open_str_wk, close_str_wk = market_hours[target_mkt]["weekday"]
                open_str_we, close_str_we = market_hours[target_mkt]["weekend"]
                
                def parse_mnts(t_str):
                    parts = t_str.split(':')
                    return int(parts[0]) * 60 + int(parts[1])
                    
                st_mins = st_dt.hour * 60 + st_dt.minute
                end_mins = st_mins + 9 * 60
                
                o_wk, c_wk = parse_mnts(open_str_wk), parse_mnts(close_str_wk)
                if c_wk <= o_wk: c_wk += 24*60
                o_we, c_we = parse_mnts(open_str_we), parse_mnts(close_str_we)
                if c_we <= o_we: c_we += 24*60
                
                end_dt = st_dt + timedelta(hours=9)
                b1_s = st_dt + timedelta(hours=1.5)
                b1_e = b1_s + timedelta(minutes=15)
                l_s = st_dt + timedelta(hours=3.5)
                l_e = l_s + timedelta(hours=1)
                b2_s = st_dt + timedelta(hours=7.5)
                b2_e = b2_s + timedelta(minutes=15)
                
                for off_pair in off_pairs:
                    dummy_rows_for_nh = []
                    desc_off_days = []
                    valid_shift = True
                    
                    for d_str in tb_dates:
                        dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
                        wd = dt_obj.weekday()
                        
                        if wd in off_pair:
                            if desc_off_days.count(dt_obj.strftime("%A")) == 0:
                                desc_off_days.append(dt_obj.strftime("%A"))
                            continue
                            
                        # Validate shift against this specific working day
                        if wd >= 5: # Weekend
                            if st_mins < o_we or end_mins > c_we:
                                valid_shift = False
                                break
                        else: # Weekday
                            if st_mins < o_wk or end_mins > c_wk:
                                valid_shift = False
                                break
                                
                    if not valid_shift: continue
                    
                    for d_str in tb_dates:
                        dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
                        base_date_str = dt_obj.strftime("%m/%d/%Y")
                        wd = dt_obj.weekday()
                        
                        if wd in off_pair:
                            continue
                            
                        start_str = f"{base_date_str} {st_dt.strftime('%I:%M %p')}"
                        end_str = f"{base_date_str} {end_dt.strftime('%I:%M %p')}"
                        shift_assign_str = f"{start_str} - {end_str} Phone & Chat"
                        events_str = f"Break {base_date_str} {b1_s.strftime('%I:%M %p')} - {base_date_str} {b1_e.strftime('%I:%M %p')} ; Lunch {base_date_str} {l_s.strftime('%I:%M %p')} - {base_date_str} {l_e.strftime('%I:%M %p')} ; Break {base_date_str} {b2_s.strftime('%I:%M %p')} - {base_date_str} {b2_e.strftime('%I:%M %p')}"
                        
                        dummy_rows_for_nh.append({
                            "Date": base_date_str,
                            "Scheduling Period": target_mkt,
                            "Shift Assignment": shift_assign_str,
                            "Shift Events": events_str,
                            self.emp_col: f"NewHire_{nh_idx+1}"
                        })
                        
                    if not dummy_rows_for_nh: continue
                    
                    if mode == "fast":
                        coverage_score = 0
                        for d_str in tb_dates:
                            dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
                            if dt_obj.weekday() in off_pair: continue
                            
                            curr_dt = st_dt
                            for i in range(36):
                                time_str = curr_dt.strftime("%H:%M")
                                head_val = 0 if i == 6 or (14 <= i <= 17) or i == 30 else 1
                                variance = deficit_map.get((d_str, time_str), 0)
                                if variance < 0:
                                    coverage_score += min(-variance, head_val)
                                curr_dt += timedelta(minutes=15)
                                
                        if coverage_score > best_lift:
                            best_lift = coverage_score
                            best_dummy_rows = dummy_rows_for_nh
                            best_desc = {
                                "Shift": f"{st_time}-{end_dt.strftime('%H:%M')}",
                                "Days Off": ", ".join(desc_off_days),
                                "Skill": "Phone & Chat"
                            }
                    else:
                        df_test = pd.concat([df_sch_current, pd.DataFrame(dummy_rows_for_nh)], ignore_index=True)
                        
                        test_slas = []
                        test_vols = []
                        for d_str in tb_dates:
                            dt_obj = datetime.strptime(d_str, "%Y-%m-%d")
                            if dt_obj.weekday() in off_pair:
                                # Use initial SLA for off days to save calculation time
                                idx = tb_dates.index(d_str)
                                test_slas.append(init_slas[idx])
                                test_vols.append(init_vols[idx])
                            else:
                                df_merged = self.core_math_engine(df_forecast, df_test, target_markets, market_hours, d_str, d_str)
                                if not df_merged.empty:
                                    test_slas.append(np.average(df_merged['SLA'], weights=df_merged['Volume']) if df_merged['Volume'].sum() > 0 else df_merged['SLA'].mean())
                                    test_vols.append(df_merged['Volume'].sum())
                                    
                        if sum(test_vols) > 0:
                            test_overall_sla = np.average(test_slas, weights=test_vols)
                        else:
                            test_overall_sla = np.mean(test_slas) if test_slas else 0
                            
                        lift = test_overall_sla - init_overall_sla
                        
                        if lift > best_lift:
                            best_lift = lift
                            best_dummy_rows = dummy_rows_for_nh
                            best_overall_sla = test_overall_sla
                            best_desc = {
                                "Shift": f"{st_time}-{end_dt.strftime('%H:%M')}",
                                "Days Off": ", ".join(desc_off_days),
                                "Skill": "Phone & Chat"
                            }
                        
            if best_desc:
                df_sch_current = pd.concat([df_sch_current, pd.DataFrame(best_dummy_rows)], ignore_index=True)
                
                # Recalculate daily init array to be accurate for next NH and output SLA lift in both modes
                init_slas = []
                init_vols = []
                for d_str in tb_dates:
                    df_merged = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, d_str, d_str)
                    if not df_merged.empty:
                        init_slas.append(np.average(df_merged['SLA'], weights=df_merged['Volume']) if df_merged['Volume'].sum() > 0 else df_merged['SLA'].mean())
                        init_vols.append(df_merged['Volume'].sum())
                    else:
                        init_slas.append(0.0)
                        init_vols.append(0)
                        
                if sum(init_vols) > 0:
                    best_overall_sla = np.average(init_slas, weights=init_vols)
                else:
                    best_overall_sla = np.mean(init_slas) if init_slas else 0
                    
                init_overall_sla = best_overall_sla
                        
                nh_results.append({
                    "NH": f"NH {nh_idx+1}",
                    "Skill": best_desc["Skill"],
                    "Shift": best_desc["Shift"],
                    "Days Off": best_desc["Days Off"],
                    "Lift": best_lift,
                    "New SLA": best_overall_sla,
                    "Daily SLAs": init_slas.copy()
                })
                
        # Calculate Final Data for Heatmap and Daily Stats
        all_merged_dfs = []
        for d_str in tb_dates:
            df_merged = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, d_str, d_str)
            if not df_merged.empty:
                df_merged['Date_Str'] = d_str
                # Add a 30min bucket string
                df_merged['30min'] = df_merged['Interval'].dt.floor('30min').dt.strftime('%H:%M')
                all_merged_dfs.append(df_merged)
                
        final_merged_df = pd.concat(all_merged_dfs, ignore_index=True) if all_merged_dfs else pd.DataFrame()
                
        # --- Save math results to the app state ---
        self.nh_results_data = nh_results
        self.nh_original_overall_sla = original_overall_sla
        self.nh_original_daily_slas = original_daily_slas
        self.nh_final_merged_df = final_merged_df
        self.nh_tb_dates = tb_dates
        self.nh_mode = mode
        
        # --- Safely trigger the NEW UI layout update on the main thread ---
        self.after(0, self.update_nh_roster_ui)

    # ---------------- MATHEMATICS ---------------- #
    def erlang_c_sla(self, agents, volume, aht, target_time, interval_sec=900):
        if volume <= 0: return 1.0
        if agents <= 0: return 0.0
            
        intensity = (volume * aht) / interval_sec
        
        a_floor = int(math.floor(agents))
        a_ceil = int(math.ceil(agents))
        
        def calc_single_sla(num_agents):
            if num_agents <= intensity: return 0.0
            
            inv_b = 1.0
            for i in range(1, num_agents + 1):
                inv_b = 1.0 + inv_b * (i / intensity)
            b = 1.0 / inv_b
            
            prob_delay = b / (1 - (intensity / num_agents) * (1 - b))
            prob_delay = max(0.0, min(1.0, prob_delay))
            
            power = -(num_agents - intensity) * (target_time / aht)
            pr_wait_gt_target = prob_delay * math.exp(power)
            
            sla = 1.0 - pr_wait_gt_target
            return max(0.0, min(1.0, sla))
            
        if a_floor == a_ceil:
            return calc_single_sla(a_floor)
            
        sla_floor = calc_single_sla(a_floor)
        sla_ceil = calc_single_sla(a_ceil)
        
        fraction = agents - a_floor
        sla = sla_floor + fraction * (sla_ceil - sla_floor)
        return max(0.0, min(1.0, sla))

    def calc_req_agents(self, volume, aht, target_time, target_sla=0.80, interval_sec=900):
        if volume <= 0: return 0.0
        intensity = (volume * aht) / interval_sec
        agents = max(1, int(math.floor(intensity)))
        while True:
            sla_val = self.erlang_c_sla(agents, volume, aht, target_time, interval_sec)
            if sla_val >= target_sla:
                return agents
            agents += 1
            if agents > intensity + 300: # Safety upper bound
                return agents



    # ---------------- PARSING ---------------- #
    def parse_time_offs(self):
        return [
            "bereavement", "bypass pto", "callout", "circumcision", "family care",
            "holiday", "maternity", "no call no show", "paternity", "pto", 
            "sick leave", "suspended", "technical pto", "the break tun", "unpaid time off"
        ]

    def parse_fct(self, filepath):
        df = pd.read_excel(filepath)
        df.columns = [c.strip() for c in df.columns]
        
        records = []
        for _, row in df.iterrows():
            try:
                dt = pd.to_datetime(row.get('Local Increment'))
                if pd.isna(dt): continue
            except: continue
                
            camp = str(row.get('Campaign Name', '')).upper()
            mkt = 'Unknown'
            for test_m in ['FR', 'UK', 'ES', 'IT']:
                if test_m in camp:
                    mkt = test_m
                    break
            
            q = str(row.get('Queue Name', '')).lower()
            if "chat" in q: chn = "Chat"
            elif "email" in q: chn = "Email"
            else: chn = "Phone"
            
            vol = float(row.get('Call Volume', 0)) if pd.notna(row.get('Call Volume')) and str(row.get('Call Volume')).strip() else 0.0
            aht = float(row.get('AHT', 0)) if pd.notna(row.get('AHT')) and str(row.get('AHT')).strip() else 0.0
            
            records.append({'Interval': dt, 'Market': mkt, 'Channel': chn, 'Volume': vol, 'AHT': aht})
            
        return pd.DataFrame(records)

    def parse_verint_schedule(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f: lines = f.readlines()
        except UnicodeDecodeError:
            with open(filepath, 'r', encoding='utf-16') as f: lines = f.readlines()
                
        header = [x.strip() for x in lines[0].strip('\n').split('\t')]
        records = []
        current_date_str = None
        for line in lines[1:]:
            parts = line.strip('\n').split('\t')
            if len(parts) == 1 and re.match(r'\d{2}/\d{2}/\d{4}', parts[0]):
                current_date_str = parts[0]
            elif len(parts) >= 8:
                rec = {header[i]: parts[i] if i < len(parts) else "" for i in range(len(header))}
                if 'Date' not in rec: rec['Date'] = current_date_str
                records.append(rec)
        return pd.DataFrame(records)

    def process_supply_fte(self, df_sch):
        time_offs = self.parse_time_offs()
        supply = {}

        for _, row in df_sch.iterrows():
            s_period = str(row.get('Scheduling Period', '')).upper()
            mkt = 'Unknown'
            for test_m in ['FR', 'UK', 'ES', 'IT']:
                if test_m in s_period:
                    mkt = test_m
                    break
            
            shift_assign = str(row.get('Shift Assignment', '')).strip()
            if not shift_assign or shift_assign.lower() == 'off': continue
                
            shift_assign_lower = shift_assign.lower()
            
            is_phone = "phone" in shift_assign_lower
            is_chat = "chat" in shift_assign_lower
            is_email = "email" in shift_assign_lower
            
            if not (is_phone or is_chat or is_email):
                continue
            
            if is_phone and is_chat: primary_chn = "Dual"
            elif is_phone: primary_chn = "Phone"
            elif is_chat: primary_chn = "Chat"
            elif is_email: primary_chn = "Email"
                
            times = re.findall(r'\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M', shift_assign)
            if len(times) == 2:
                try:
                    s_start = datetime.strptime(times[0], '%m/%d/%Y %I:%M %p')
                    s_end = datetime.strptime(times[1], '%m/%d/%Y %I:%M %p')
                except: continue
            else: continue
                
            shift_events = str(row.get('Shift Events', '')).split(';')
            events = []
            for ev_str in shift_events:
                ev_str = ev_str.strip()
                if not ev_str: continue
                ev_times = re.findall(r'\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M', ev_str)
                if len(ev_times) == 2:
                    try:
                        e_s = datetime.strptime(ev_times[0], '%m/%d/%Y %I:%M %p')
                        e_e = datetime.strptime(ev_times[1], '%m/%d/%Y %I:%M %p')
                        e_name = ev_str[:ev_str.find(ev_times[0])].strip(' .').lower()
                        events.append({'name': e_name, 'start': e_s, 'end': e_e})
                    except: pass
                        
            current = s_start
            while current < s_end:
                interval_end = current + timedelta(minutes=15)
                midpoint = current + timedelta(minutes=7, seconds=30)
                
                state = "Productive"
                active_chn = primary_chn
                
                for ev in events:
                    if ev['start'] <= midpoint < ev['end']:
                        if any(t_off in ev['name'] for t_off in time_offs):
                            state = "OOF"
                        elif "phone" in ev['name'] and "chat" in ev['name']:
                            state, active_chn = "Productive", "Dual"
                        elif "phone" in ev['name']:
                            state, active_chn = "Productive", "Phone"
                        elif "chat" in ev['name']:
                            state, active_chn = "Productive", "Chat"
                        elif "email" in ev['name']:
                            state, active_chn = "Productive", "Email"
                        else:
                            state = "Shrinkage_InOffice"
                        break
                
                if state == "Productive":
                    if active_chn == "Backoffice" and not self.chk_backoffice.get():
                        pass 
                    else:
                        if active_chn == "Backoffice": active_chn = "Phone" # Default mapped fallback
                        key = (mkt, active_chn, current)
                        supply[key] = supply.get(key, 0.0) + 1.0
                
                current = interval_end
        
        return pd.DataFrame([
            {'Market': k[0], 'Channel': k[1], 'Interval': k[2], 'FTE': v}
            for k, v in supply.items()
        ])

    def core_math_engine(self, df_forecast, df_sch_raw, target_markets, market_hours, start_d, end_d):
        m_pattern = "|".join(target_markets) if target_markets else "XYZ_NO_MATCH"
        df_sch_mod = df_sch_raw[df_sch_raw['Scheduling Period'].str.contains(m_pattern, na=False, case=False)]
        df_forecast_mod = df_forecast[df_forecast['Market'].isin(target_markets)]

        df_supply = self.process_supply_fte(df_sch_mod)

        if not df_supply.empty and not df_forecast_mod.empty:
            df_supply['Date_Str'] = df_supply['Interval'].dt.strftime('%Y-%m-%d')
            valid_dt = set(df_supply['Date_Str'].unique())
            df_supply.drop(columns=['Date_Str'], inplace=True)
            
            df_forecast_mod = df_forecast_mod.copy()
            df_forecast_mod['Date_Str'] = df_forecast_mod['Interval'].dt.strftime('%Y-%m-%d')
            df_forecast_mod = df_forecast_mod[df_forecast_mod['Date_Str'].isin(valid_dt)]
            df_forecast_mod.drop(columns=['Date_Str'], inplace=True)

            df_supply_pivot = df_supply.pivot_table(index=['Interval', 'Market'], columns='Channel', values='FTE', aggfunc='sum').fillna(0).reset_index()
            for c in ['Phone', 'Chat', 'Email', 'Dual']:
                if c not in df_supply_pivot.columns: df_supply_pivot[c] = 0.0

            df_forecast_pivot = df_forecast_mod.pivot_table(index=['Interval', 'Market'], columns='Channel', values=['Volume', 'AHT'], aggfunc='sum').fillna(0).reset_index()
            df_forecast_pivot.columns = [f"{col[0]}_{col[1]}" if col[1] else col[0] for col in df_forecast_pivot.columns]
            for c in ['Volume_Phone', 'Volume_Chat', 'Volume_Email', 'AHT_Phone', 'AHT_Chat', 'AHT_Email']:
                if c not in df_forecast_pivot.columns: df_forecast_pivot[c] = 0.0

            df_sim = pd.merge(df_forecast_pivot, df_supply_pivot, on=['Interval', 'Market'], how='outer').fillna(0)
            
            df_sim['Date_Str'] = df_sim['Interval'].dt.strftime('%Y-%m-%d')
            df_sim = df_sim[(df_sim['Date_Str'] >= start_d) & (df_sim['Date_Str'] <= end_d)]
            df_sim.drop(columns=['Date_Str'], inplace=True)
        else:
            return pd.DataFrame()

        records = []
        for _, row in df_sim.iterrows():
            mkt = row['Market']
            dt = row['Interval']
            
            phone_aht = row['AHT_Phone']
            chat_aht = row['AHT_Chat']
            vol_mod = 0.0
            abs_mod = 0.0
            
            if mkt in self.market_vars:
                mvars = self.market_vars[mkt]
                val = mvars["ph_aht"].get()
                if val.strip(): phone_aht = float(val) * 60.0
                val = mvars["ch_aht"].get()
                if val.strip(): chat_aht = float(val) * 60.0
                
                try: chat_conc = float(mvars["ch_conc"].get())
                except: chat_conc = 2.0
                try: occ = float(mvars["occ"].get()) / 100.0
                except: occ = 0.85
                try: vol_mod = float(mvars["vol_mod"].get()) / 100.0
                except: vol_mod = 0.0
                try: abs_mod = float(mvars["abs_mod"].get()) / 100.0
                except: abs_mod = 0.0
            else:
                chat_conc = 2.0
                occ = 0.85

            phone_vol = row['Volume_Phone'] * (1 + vol_mod)
            chat_vol = row['Volume_Chat'] * (1 + vol_mod)
            phone_fte_dedicated = row['Phone'] * (1 - abs_mod)
            chat_fte_dedicated = row['Chat'] * (1 - abs_mod)
            dual_fte = row['Dual'] * (1 - abs_mod)

            req_phone = self.calc_req_agents(phone_vol, phone_aht, target_time=60, target_sla=0.80, interval_sec=900)
            req_chat_scaled = self.calc_req_agents(chat_vol, chat_aht, target_time=30, target_sla=0.80, interval_sec=900)
            req_chat = req_chat_scaled / chat_conc if chat_conc > 0 else 0

            alloc_phone = 0.0
            alloc_chat = 0.0
            remaining_dual = dual_fte
            
            step = 0.1
            while remaining_dual > 0:
                chunk = min(step, remaining_dual)
                curr_sla_p = self.erlang_c_sla(phone_fte_dedicated + alloc_phone, phone_vol, phone_aht, 60, 900)
                curr_sla_c = self.erlang_c_sla((chat_fte_dedicated + alloc_chat) * chat_conc, chat_vol, chat_aht, 30, 900)
                
                if curr_sla_p <= curr_sla_c: alloc_phone += chunk
                else: alloc_chat += chunk
                remaining_dual -= chunk
                    
            final_phone_fte = phone_fte_dedicated + alloc_phone
            final_chat_fte = chat_fte_dedicated + alloc_chat

            if final_phone_fte <= 0 and phone_vol <= 0: sla_phone = 1.0
            elif final_phone_fte <= 0 and phone_vol > 0: sla_phone = 0.0
            else:
                sla_phone = self.erlang_c_sla(final_phone_fte, phone_vol, phone_aht, target_time=60, interval_sec=900)
                max_occ_fte = final_phone_fte * occ
                req_p_occ = (phone_vol * phone_aht) / 900.0
                if req_p_occ > max_occ_fte and max_occ_fte > 0:
                    sla_phone = min(sla_phone, max_occ_fte / req_p_occ)
            
            head_variance_phone = final_phone_fte - req_phone
            records.append({'Interval': dt, 'Market': mkt, 'Channel': 'Phone', 'Volume': phone_vol, 'AHT': phone_aht, 'FTE': final_phone_fte, 'SLA': sla_phone, 'Head_Variance': head_variance_phone})

            if final_chat_fte <= 0 and chat_vol <= 0: sla_chat = 1.0
            elif final_chat_fte <= 0 and chat_vol > 0: sla_chat = 0.0
            else:
                agents_scaled = final_chat_fte * chat_conc
                sla_chat = self.erlang_c_sla(agents_scaled, chat_vol, chat_aht, target_time=30, interval_sec=900)
                max_occ_slots = agents_scaled * occ
                req_c_occ = (chat_vol * chat_aht) / 900.0
                if req_c_occ > max_occ_slots and max_occ_slots > 0:
                    sla_chat = min(sla_chat, max_occ_slots / req_c_occ)
            
            head_variance_chat = final_chat_fte - req_chat
            records.append({'Interval': dt, 'Market': mkt, 'Channel': 'Chat', 'Volume': chat_vol, 'AHT': chat_aht, 'FTE': final_chat_fte, 'SLA': sla_chat, 'Head_Variance': head_variance_chat})

        df_merged = pd.DataFrame(records)
        
        valid_rows = []
        for _, row in df_merged.iterrows():
            is_val = True
            mkt = row['Market']
            if mkt in market_hours and row['Channel'] != 'Email':
                dt = row['Interval']
                is_weekend = dt.weekday() >= 5
                o, c = market_hours[mkt]["weekend"] if is_weekend else market_hours[mkt]["weekday"]
                tm = dt.strftime('%H:%M')
                if tm < o or tm >= c:
                    is_val = False
            valid_rows.append(is_val)
        
        if df_merged.empty:
            return df_merged
        return df_merged[valid_rows]

    def run_simulation(self):
        self.tabview.set("Dashboard")
        fct = self.fct_path.get()
        if not fct or not self.sch_paths:
            messagebox.showwarning("Warning", "Please strictly load both forecast file and schedule file(s) to proceed.")
            return
            
        try:
            target_markets = [m for m, var in self.market_checkboxes.items() if var.get()]

            market_hours = {}
            for mkt, vars in self.market_vars.items():
                market_hours[mkt] = {
                    "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                    "weekend": (vars["we_o"].get(), vars["we_c"].get())
                }

            # Execute Core Parsers
            start_d = self.opt_date_start.get().strip()
            end_d = self.opt_date_end.get().strip()
            if start_d == "Select Schedule" or end_d == "Select Schedule" or not start_d or not end_d:
                messagebox.showwarning("Warning", "Please strictly load schedule file(s) first and select a date range.")
                return
            
            start_dt = datetime.strptime(start_d, "%Y-%m-%d")
            end_dt = datetime.strptime(end_d, "%Y-%m-%d")
            
            if (end_dt - start_dt).days < 0:
                messagebox.showerror("Error", "Start Date must be before or equal to End Date.")
                return
            if (end_dt - start_dt).days >= 7:
                messagebox.showwarning("Warning", f"Maximum date range is 7 days. Your selection is {(end_dt - start_dt).days + 1} days. Please limit the range to 7 days or less.")
                return

            df_forecast = self.parse_fct(fct)
            
            # Parse all schedules
            dfs_sch = []
            for sp in self.sch_paths:
                dfs_sch.append(self.parse_verint_schedule(sp))
            df_sch_raw = pd.concat(dfs_sch, ignore_index=True)

            # Filter Schedule by Target Market
            df_merged = self.core_math_engine(df_forecast, df_sch_raw, target_markets, market_hours, start_d, end_d)
            if df_merged.empty:
                messagebox.showerror("Parse Null", "One of the files resulted in zero valid records parsed after filtering.")
                return

            # ---------------- PLOT PROCESSING ---------------- #
            df_merged['Market_Channel'] = df_merged['Market'] + " " + df_merged['Channel']
            
            # Create Overall aggregation
            df_overall = df_merged.copy()
            df_overall['Channel'] = 'Overall'
            df_overall['Market_Channel'] = df_overall['Market'] + " Overall"
            
            # Combine Back for calculating aggregated averages properly
            df_extended = pd.concat([df_merged, df_overall], ignore_index=True)
            
            # Calculate Daily SLA across ALL channels first (including Email)
            daily_slas = []
            for mc, group in df_extended.groupby('Market_Channel'):
                vol_sum = group['Volume'].sum()
                if vol_sum > 0:
                    val = np.average(group['SLA'], weights=group['Volume'])
                else:
                    val = group['SLA'].mean()
                daily_slas.append({'30min': 'Daily SLA', 'Market_Channel': mc, 'SLA': val})

            # Calculate Daily SLA PER DATE in the selected range for the sidebar panel
            df_extended['Date_Label'] = df_extended['Interval'].dt.strftime('%Y-%m-%d')
            daily_by_date = {}
            for (dt_lbl, mc), group in df_extended.groupby(['Date_Label', 'Market_Channel']):
                vol_sum = group['Volume'].sum()
                if vol_sum > 0:
                    val = np.average(group['SLA'], weights=group['Volume'])
                else:
                    val = group['SLA'].mean()
                if dt_lbl not in daily_by_date:
                    daily_by_date[dt_lbl] = []
                daily_by_date[dt_lbl].append((mc, val))

            # Clear previous side summary entries
            for widget in self.scroll_summary.winfo_children():
                widget.destroy()
                
            if not daily_by_date:
                lbl_empty = ctk.CTkLabel(self.scroll_summary, text="No simulation results yet.\nRun the simulation to calculate.", text_color="gray")
                lbl_empty.pack(pady=20)
            else:
                for date_str in sorted(daily_by_date.keys()):
                    card = ctk.CTkFrame(self.scroll_summary, fg_color="#ffffff", corner_radius=6)
                    card.pack(fill="x", pady=6, padx=5)
                    
                    lbl_date = ctk.CTkLabel(card, text=date_str, font=ctk.CTkFont(size=13, weight="bold"), text_color="black")
                    lbl_date.pack(anchor="w", padx=10, pady=(6, 2))
                    
                    items = daily_by_date[date_str]
                    items_sorted = sorted(items, key=lambda x: (1 if "Overall" in x[0] else 0, x[0]))
                    
                    for channel_str, sla_val in items_sorted:
                        row_f = ctk.CTkFrame(card, fg_color="transparent")
                        row_f.pack(fill="x", padx=10, pady=2)
                        
                        lbl_chn = ctk.CTkLabel(row_f, text=channel_str, font=ctk.CTkFont(size=11), text_color="black")
                        lbl_chn.pack(side="left")
                        
                        color = "#4CAF50" if sla_val >= 0.8 else ("#FF9800" if sla_val >= 0.6 else "#F44336")
                        lbl_val = ctk.CTkLabel(row_f, text=f"{sla_val * 100:.1f}%", font=ctk.CTkFont(size=11, weight="bold"), text_color=color)
                        lbl_val.pack(side="right")

            # Render custom layout
            # --- POPULATE KPI CARDS ---
            total_vol = df_merged['Volume'].sum()
            phone_vol = df_merged[df_merged['Channel'] == 'Phone']['Volume'].sum()
            chat_vol = df_merged[df_merged['Channel'] == 'Chat']['Volume'].sum()
            avg_sla = np.average(df_merged['SLA'], weights=df_merged['Volume']) if total_vol > 0 else df_merged['SLA'].mean()
            
            self.lbl_kpi_sla.configure(text=f"{avg_sla * 100:.1f}%", text_color="#4CAF50" if avg_sla >= 0.8 else "#F44336")
            self.lbl_kpi_phone_vol.configure(text=f"{int(phone_vol):,}")
            self.lbl_kpi_chat_vol.configure(text=f"{int(chat_vol):,}")

            # Render custom layout
            self.render_heatmap(df_extended)

        except Exception as e:
            messagebox.showerror("Simulation Error", str(e))

    def render_heatmap(self, df, parent_frame=None):
        if parent_frame is None:
            parent_frame = self.plot_frame
            
        for widget in parent_frame.winfo_children(): widget.destroy()

        if df.empty:
            ctk.CTkLabel(parent_frame, text="No Data to display.").pack(fill="both")
            return
            
        df_plot = df[df['Channel'].isin(['Phone', 'Chat'])].copy()
        if df_plot.empty:
            ctk.CTkLabel(parent_frame, text="No Phone or Chat Data to display.").pack(fill="both")
            return
            
        df_plot['Date_Str'] = df_plot['Interval'].dt.strftime('%d/%m')
        df_plot['Weekday'] = df_plot['Interval'].dt.strftime('%a')
        df_plot['30min'] = df_plot['Interval'].dt.floor('30min').dt.strftime('%H:%M')

        fig, axes = plt.subplots(1, 2, figsize=(14, 8), facecolor="#ffffff")
        self.dashboard_fig = fig  # Save figure to memory for PDF export
        axes = np.atleast_1d(axes)
        
        channels = ['Phone', 'Chat']
        cmap = plt.get_cmap('RdYlGn')
        import matplotlib.colors as mcolors
        norm = mcolors.TwoSlopeNorm(vmin=-5, vcenter=0, vmax=5)

        for ax, chn in zip(axes, channels):
            df_c = df_plot[df_plot['Channel'] == chn]
            if df_c.empty:
                ax.axis('off')
                ax.set_title(f"No Data for {chn}")
                continue

            var_int = df_c.groupby(['Interval', '30min', 'Date_Str', 'Weekday'], as_index=False).agg({'Head_Variance': 'sum', 'Volume':'sum'})
            matrix = var_int.groupby(['30min', 'Date_Str'])['Head_Variance'].mean().unstack(level=1).fillna(0)
            dates = sorted(list(set(df_c['Date_Str'])))
            for d in dates:
                if d not in matrix.columns: matrix[d] = 0.0
            matrix = matrix[dates]
            
            def day_rollups(x):
                v = x['Volume'].sum()
                sla = np.average(x['SLA'], weights=x['Volume']) if v > 0 else x['SLA'].mean()
                aht = np.average(x['AHT'], weights=x['Volume']) / 60.0 if v > 0 else 0.0
                return pd.Series({'SL Expected': sla, 'FC': v, 'AHT': aht})
                
            rollups = df_c.groupby('Date_Str').apply(day_rollups, include_groups=False).reindex(dates).fillna(0)
            
            times = list(matrix.index)
            y_labels = times + [" ", "SL Expected", "FC", "AHT"]
            x_labels = dates
            
            data_rows = len(y_labels)
            data_cols = len(x_labels)
            
            # FIX: Pushed left margin to -2.3, pushed bottom margin to +0.8 so nothing clips
            ax.set_xlim(-2.3, data_cols)
            ax.set_ylim(data_rows + 1.8, -4.5) 
            ax.axis('off')
            
            # --- 1. TITLE TOP BAR (SaaS Navy) ---
            mkt_label = "Overall"
            rect = plt.Rectangle((-2.3, -3.8), data_cols + 2.3, 1.2, facecolor='#1E1E2F', edgecolor='white', lw=1)
            ax.add_patch(rect)
            
            # Anchor left
            ax.text(-2.1, -3.2, f"{mkt_label} {chn}", color='white', fontweight='bold', ha='left', va='center', fontsize=12)
            
            # --- 2. HEADER ROW 1: WEEKDAY (Soft Slate) ---
            rect = plt.Rectangle((-2.3, -1.5), 1.8, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
            ax.add_patch(rect)
            ax.text(-1.4, -1, 'Weekday', color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
            for j, d in enumerate(dates):
                wd = df_c[df_c['Date_Str'] == d]['Weekday'].iloc[0]
                rect = plt.Rectangle((j-0.5, -1.5), 1, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
                ax.add_patch(rect)
                ax.text(j, -1, wd.upper(), color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
                
            # --- 3. HEADER ROW 2: DATE (Dark Accent) ---
            rect = plt.Rectangle((-2.3, -0.5), 1.8, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
            ax.add_patch(rect)
            ax.text(-1.4, 0, 'Time / Date', color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
            for j, d in enumerate(dates):
                rect = plt.Rectangle((j-0.5, -0.5), 1, 1, facecolor='#2A2A3C', edgecolor='white', lw=1)
                ax.add_patch(rect)
                ax.text(j, 0, d, color='white', fontweight='bold', ha='center', va='center', fontsize=10)
                
            # --- 4. MATRIX BODY ---
            for i, tm in enumerate(times):
                y = i + 1
                rect = plt.Rectangle((-2.3, y-0.5), 1.8, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
                ax.add_patch(rect)
                ax.text(-1.4, y, tm, color='#334155', fontweight='bold', ha='center', va='center', fontsize=9)
                
                for j, d in enumerate(dates):
                    val = matrix.at[tm, d]
                    c = cmap(norm(val))
                    rect = plt.Rectangle((j-0.5, y-0.5), 1, 1, facecolor=c, edgecolor='white', lw=1, alpha=0.75)
                    ax.add_patch(rect)
                    ax.text(j, y, f"{val:+.1f}", color='black', ha='center', va='center', fontsize=9)
            
            # --- 5. BOTTOM AGGREGATION METRICS (Modern Pastels) ---
            y_sl = len(times) + 2
            rect = plt.Rectangle((-2.3, y_sl-0.5), 1.8, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
            ax.add_patch(rect)
            ax.text(-1.4, y_sl, 'SL Expected', color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
            for j, d in enumerate(dates):
                val = rollups.at[d, 'SL Expected']
                bgcolor = "#D1FAE5" if val >= 0.8 else ("#FEF3C7" if val >= 0.6 else "#FEE2E2") 
                textcolor = "#065F46" if val >= 0.8 else ("#92400E" if val >= 0.6 else "#991B1B") 
                rect = plt.Rectangle((j-0.5, y_sl-0.5), 1, 1, facecolor=bgcolor, edgecolor='white', lw=1)
                ax.add_patch(rect)
                ax.text(j, y_sl, f"{val*100:.1f}%", color=textcolor, ha='center', va='center', fontsize=10, fontweight='bold')
                
            y_fc = y_sl + 1
            rect = plt.Rectangle((-2.3, y_fc-0.5), 1.8, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
            ax.add_patch(rect)
            ax.text(-1.4, y_fc, 'FC Vol', color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
            for j, d in enumerate(dates):
                val = rollups.at[d, 'FC']
                rect = plt.Rectangle((j-0.5, y_fc-0.5), 1, 1, facecolor='#E0E7FF', edgecolor='white', lw=1)
                ax.add_patch(rect)
                ax.text(j, y_fc, f"{int(val)}", color='#1E40AF', fontweight='bold', ha='center', va='center', fontsize=9)
                
            y_aht = y_fc + 1
            rect = plt.Rectangle((-2.3, y_aht-0.5), 1.8, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
            ax.add_patch(rect)
            ax.text(-1.4, y_aht, 'AHT (m)', color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
            for j, d in enumerate(dates):
                val = rollups.at[d, 'AHT']
                rect = plt.Rectangle((j-0.5, y_aht-0.5), 1, 1, facecolor='#E0E7FF', edgecolor='white', lw=1)
                ax.add_patch(rect)
                ax.text(j, y_aht, f"{val:.1f}", color='#1E40AF', fontweight='bold', ha='center', va='center', fontsize=9)

        plt.tight_layout(pad=2.0)

        canvas = FigureCanvasTkAgg(fig, master=parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=ctk.BOTH, expand=True)

    def setup_opt_tab(self):
        self.tab_opt.configure(fg_color="transparent")
        self.tab_opt.grid_columnconfigure(0, weight=0, minsize=340)
        self.tab_opt.grid_columnconfigure(1, weight=1)
        self.tab_opt.grid_rowconfigure(0, weight=1)

        # --- LEFT CONTROLS CARD ---
        opt_controls = ctk.CTkFrame(self.tab_opt, width=300, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        opt_controls.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        opt_controls.grid_propagate(False)

        ctk.CTkLabel(opt_controls, text="Shift Optimization Engine", font=ctk.CTkFont(size=16, weight="bold"), text_color="#0F172A").pack(pady=(20, 10))

        ctk.CTkLabel(opt_controls, text="Target Market:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.opt_opt_market = ctk.CTkOptionMenu(opt_controls, values=["None"], fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_opt_market.pack(fill="x", padx=20, pady=2)

        ctk.CTkLabel(opt_controls, text="Date Range (7 days):", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 0))
        self.opt_opt_start = ctk.CTkOptionMenu(opt_controls, values=["-"], command=self.on_opt_start_change, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_opt_start.pack(fill="x", padx=20, pady=5)
        self.opt_opt_end = ctk.CTkOptionMenu(opt_controls, values=["-"], fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#A0A0B5", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.opt_opt_end.pack(fill="x", padx=20, pady=(2, 15))

        self.btn_opt_run_fast = ctk.CTkButton(opt_controls, text="⚡ Fast Optimization", command=lambda: threading.Thread(target=self.run_opt_thread, kwargs={'mode': 'fast'}).start(), fg_color="#3B82F6", hover_color="#2563EB", font=ctk.CTkFont(weight="bold"), height=35)
        self.btn_opt_run_fast.pack(fill="x", padx=20, pady=(10, 5))

        self.btn_opt_run_deep = ctk.CTkButton(opt_controls, text="⚙️ Deep Optimization", command=lambda: threading.Thread(target=self.run_opt_thread, kwargs={'mode': 'deep'}).start(), fg_color="#4CAF50", hover_color="#45a049", font=ctk.CTkFont(weight="bold"), height=38)
        self.btn_opt_run_deep.pack(fill="x", padx=20, pady=5)

        self.lbl_opt_progress = ctk.CTkLabel(opt_controls, text="", text_color="gray")
        self.lbl_opt_progress.pack(pady=5)

        # --- RIGHT SCROLLABLE OUTPUT CONTAINER ---
        self.opt_content_frame = ctk.CTkScrollableFrame(self.tab_opt, fg_color="transparent")
        self.opt_content_frame.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=10, pady=10)

        ctk.CTkLabel(self.opt_content_frame, text="Recommended Profile Adjustments", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A").pack(anchor="w", padx=10, pady=(10, 5))
        self.opt_actions_container = ctk.CTkFrame(self.opt_content_frame, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.opt_actions_container.pack(fill="x", padx=10, pady=5)
        
        self.opt_actions_header = ctk.CTkFrame(self.opt_actions_container, fg_color="transparent", height=38)
        self.opt_actions_header.pack(fill="x", padx=10, pady=(10, 0))
        self.opt_actions_header.pack_propagate(False)
        
        self.opt_actions_frame = ctk.CTkFrame(self.opt_actions_container, fg_color="transparent")
        self.opt_actions_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(self.opt_content_frame, text="Daily Performance Forecast", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A").pack(anchor="w", padx=10, pady=(20, 5))
        self.opt_sla_container = ctk.CTkFrame(self.opt_content_frame, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.opt_sla_container.pack(fill="x", padx=10, pady=5)
        
        self.opt_sla_header = ctk.CTkFrame(self.opt_sla_container, fg_color="transparent", height=38)
        self.opt_sla_header.pack(fill="x", padx=10, pady=(10, 0))
        self.opt_sla_header.pack_propagate(False)
        
        self.opt_sla_frame = ctk.CTkFrame(self.opt_sla_container, fg_color="transparent")
        self.opt_sla_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(self.opt_content_frame, text="Optimized Net Variance Heatmap", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A").pack(anchor="w", padx=10, pady=(20, 5))
        self.opt_heatmap_frame = ctk.CTkFrame(self.opt_content_frame, height=420, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.opt_heatmap_frame.pack(fill="x", padx=10, pady=5)

    def on_opt_start_change(self, start_date_str):
        try:
            start_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
            end_dt = start_dt + timedelta(days=6)
            end_str = end_dt.strftime("%Y-%m-%d")
            self.opt_opt_end.configure(values=[end_str])
            self.opt_opt_end.set(end_str)
        except:
            pass




    def run_opt_thread(self, mode="deep"):
        self.lbl_opt_progress.configure(text=f"Running Automated Shift Optimization ({mode.title()} Mode)...")
        if hasattr(self, 'btn_opt_run_fast'): self.btn_opt_run_fast.configure(state="disabled")
        if hasattr(self, 'btn_opt_run_deep'): self.btn_opt_run_deep.configure(state="disabled")
        try:
            target_mkt = self.opt_opt_market.get()
            start_date = self.opt_opt_start.get()
            end_date = self.opt_opt_end.get()
            fct = self.fct_path.get()
            
            if not hasattr(self, 'df_sch_raw') or getattr(self, 'df_sch_raw', None) is None or getattr(self, 'df_sch_raw').empty:
                self.lbl_opt_progress.configure(text="Error: Schedule not loaded")
                if hasattr(self, 'btn_opt_run_fast'): self.btn_opt_run_fast.configure(state="normal")
                if hasattr(self, 'btn_opt_run_deep'): self.btn_opt_run_deep.configure(state="normal")
                return
                
            market_hours = {}
            for mkt, vars in self.market_vars.items():
                market_hours[mkt] = {
                    "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                    "weekend": (vars["we_o"].get(), vars["we_c"].get())
                }
                
            df_forecast = self.parse_fct(fct)
            df_sch_current = self.df_sch_raw.copy()
            target_markets = [target_mkt]
            
            tb_dates = []
            try:
                d1 = datetime.strptime(start_date, "%Y-%m-%d")
                d2 = datetime.strptime(end_date, "%Y-%m-%d")
            except:
                self.lbl_opt_progress.configure(text="Error: Invalid date range")
                if hasattr(self, 'btn_opt_run_fast'): self.btn_opt_run_fast.configure(state="normal")
                if hasattr(self, 'btn_opt_run_deep'): self.btn_opt_run_deep.configure(state="normal")
                return
                
            curr = d1
            while curr <= d2:
                tb_dates.append(curr.strftime("%Y-%m-%d"))
                curr += timedelta(days=1)
                
            m_pattern = "|".join(target_markets) if target_markets else "XYZ_NO_MATCH"
            
            # Step 1: Base SLA on raw unmodified data
            self.lbl_opt_progress.configure(text="Calculating pure baseline...")
            res_base_df = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, tb_dates[0], tb_dates[-1])
            if res_base_df.empty:
                self.lbl_opt_progress.configure(text="No baseline data.")
                if hasattr(self, 'btn_opt_run_fast'): self.btn_opt_run_fast.configure(state="normal")
                if hasattr(self, 'btn_opt_run_deep'): self.btn_opt_run_deep.configure(state="normal")
                return
                
            def get_overall_sla(res_df):
                if res_df.empty or res_df['Volume'].sum() == 0: return 0.0
                return np.average(res_df['SLA'], weights=res_df['Volume'])
                
            best_sla = get_overall_sla(res_base_df)
            best_res_df = res_base_df
            
            # Extract target market's agents to find profiles
            df_sch_mod = df_sch_current[df_sch_current['Scheduling Period'].str.contains(m_pattern, na=False, case=False)]
            agents = list(df_sch_mod[self.emp_col].dropna().unique())
            
            day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            date_objs = [datetime.strptime(d, "%Y-%m-%d") for d in tb_dates]
            day_of_week_idx = [d.weekday() for d in date_objs]
            mapped_dates = [d.strftime("%m/%d/%Y") for d in date_objs]
            
            def get_valid_starts(open_str, close_str):
                if open_str == "Closed" or close_str == "Closed": return []
                o_h, o_m = map(int, open_str.split(':'))
                c_h, c_m = map(int, close_str.split(':'))
                o_mins = o_h * 60 + o_m
                c_mins = c_h * 60 + c_m
                max_start_mins = c_mins - 9 * 60
                valid_starts = []
                for h in range(0, 24):
                    for m in [0, 30]:
                        mins = h * 60 + m
                        if o_mins <= mins <= max_start_mins:
                            valid_starts.append(f"{h:02d}:{m:02d}")
                return valid_starts
                
            day_valid_starts = []
            for d in day_of_week_idx:
                if d < 5:
                    day_valid_starts.append(get_valid_starts(market_hours[target_mkt]["weekday"][0], market_hours[target_mkt]["weekday"][1]))
                else:
                    day_valid_starts.append(get_valid_starts(market_hours[target_mkt]["weekend"][0], market_hours[target_mkt]["weekend"][1]))
            
            profiles = {}
            profile_agents = {}
            for agent in agents:
                off_days = []
                starts = []
                skills = []
                
                for idx, base_date_str in enumerate(mapped_dates):
                    a_day = df_sch_current[(df_sch_current['Date'] == base_date_str) & (df_sch_current[self.emp_col] == agent)]
                    if a_day.empty:
                        off_days.append(idx)
                        continue
                    shift_ass = str(a_day.iloc[0].get('Shift Assignment', ''))
                    if "Off" in shift_ass or "Time" in shift_ass:
                        off_days.append(idx)
                        continue
                        
                    times = re.findall(r'\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M', shift_ass)
                    if len(times) >= 1:
                        try:
                            st_dt = datetime.strptime(times[0], '%m/%d/%Y %I:%M %p')
                            skill = "Phone & Chat"
                            skill_lower = shift_ass.lower()
                            if "phone" in skill_lower and "chat" not in skill_lower: skill = "Phone"
                            elif "chat" in skill_lower and "phone" not in skill_lower: skill = "Chat"
                            elif "email" in skill_lower: skill = "Email"
                            
                            starts.append(st_dt.strftime("%H:%M"))
                            skills.append(skill)
                        except:
                            off_days.append(idx)
                    else:
                        off_days.append(idx)
                        
                if not starts: continue
                
                from collections import Counter
                maj_start = Counter(starts).most_common(1)[0][0]
                maj_skill = Counter(skills).most_common(1)[0][0]
                
                profile_key = (tuple(sorted(off_days)), maj_start, maj_skill)
                if profile_key not in profiles:
                    profiles[profile_key] = 0
                    profile_agents[profile_key] = []
                profiles[profile_key] += 1
                profile_agents[profile_key].append(agent)

            valid_target_profiles = []
            possible_off_pairs = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (0, 6)]
            all_skills = set(k[2] for k in profiles.keys())
            
            for off_pair in possible_off_pairs:
                working_days = [i for i in range(7) if i not in off_pair]
                val_starts = None
                for wd in working_days:
                    if val_starts is None: val_starts = set(day_valid_starts[wd])
                    else: val_starts = val_starts.intersection(set(day_valid_starts[wd]))
                for st in sorted(list(val_starts)):
                    for sk in all_skills:
                        valid_target_profiles.append((tuple(off_pair), st, sk))
                        
            def get_profile_active_ints(prof_key):
                off_days, start, skill = prof_key
                st_dt = datetime.strptime(start, "%H:%M")
                b1_s = st_dt + timedelta(hours=1.5)
                b1_e = b1_s + timedelta(minutes=15)
                l_s = st_dt + timedelta(hours=3.5)
                l_e = l_s + timedelta(hours=1)
                b2_s = st_dt + timedelta(hours=7.5)
                b2_e = b2_s + timedelta(minutes=15)
                
                ints = []
                curr = st_dt
                end_dt = st_dt + timedelta(hours=9)
                while curr < end_dt:
                    if not ((b1_s <= curr < b1_e) or (l_s <= curr < l_e) or (b2_s <= curr < b2_e)):
                        ints.append(curr.strftime("%H:%M"))
                    curr += timedelta(minutes=15)
                    
                active = []
                for i in range(7):
                    if i not in off_days:
                        for t in ints:
                            active.append((i, t))
                return active
                
            profile_active_cache = {}
            
            def build_shifted_df(df_base, agent_to_remove, t_prof):
                # Drops all rows for agent_to_remove from df_base and appends the new t_prof
                df_new = df_base[df_base[self.emp_col] != agent_to_remove].copy()
                off_days, start, skill = t_prof
                
                new_rows = []
                for idx, base_date_str in enumerate(mapped_dates):
                    if idx in off_days:
                        new_rows.append({
                            self.emp_col: agent_to_remove,
                            'Date': base_date_str,
                            'Scheduling Period': target_mkt,
                            'Shift Assignment': 'Off',
                            'Shift Events': ''
                        })
                    else:
                        st_dt = datetime.strptime(start, "%H:%M")
                        end_dt = st_dt + timedelta(hours=9)
                        b1_s = st_dt + timedelta(hours=1.5)
                        b1_e = b1_s + timedelta(minutes=15)
                        l_s = st_dt + timedelta(hours=3.5)
                        l_e = l_s + timedelta(hours=1)
                        b2_s = st_dt + timedelta(hours=7.5)
                        b2_e = b2_s + timedelta(minutes=15)
                        
                        start_str = f"{base_date_str} {st_dt.strftime('%I:%M %p')}"
                        end_str = f"{base_date_str} {end_dt.strftime('%I:%M %p')}"
                        shift_ass = f"{start_str} - {end_str} {skill}"
                        
                        # Fix: use ; delimiter for standard breaks
                        evts = []
                        evts.append(f"Break {base_date_str} {b1_s.strftime('%I:%M %p')} - {base_date_str} {b1_e.strftime('%I:%M %p')}")
                        evts.append(f"Lunch {base_date_str} {l_s.strftime('%I:%M %p')} - {base_date_str} {l_e.strftime('%I:%M %p')}")
                        evts.append(f"Break {base_date_str} {b2_s.strftime('%I:%M %p')} - {base_date_str} {b2_e.strftime('%I:%M %p')}")
                        
                        new_rows.append({
                            self.emp_col: agent_to_remove,
                            'Date': base_date_str,
                            'Scheduling Period': target_mkt,
                            'Shift Assignment': shift_ass,
                            'Shift Events': "; ".join(evts)
                        })
                df_append = pd.DataFrame(new_rows)
                for col in df_new.columns:
                    if col not in df_append.columns:
                        df_append[col] = ""
                # Match column order
                df_append = df_append[df_new.columns.intersection(df_append.columns)]
                df_new = pd.concat([df_new, df_append], ignore_index=True)
                return df_new
                
            current_df = df_sch_current.copy()
            current_profiles = profiles.copy()
            current_profile_agents = {k: list(v) for k, v in profile_agents.items()}
            
            MAX_MOVES = 30
            moves_made = 0
            moves_log = {}
            
            for iteration in range(MAX_MOVES):
                self.lbl_opt_progress.configure(text=f"Optimization Iteration {iteration+1} (Current SLA: {best_sla*100:.2f}%)")
                
                daily_vars = []
                for _, row in best_res_df.iterrows():
                    d_str = row['Interval'].strftime("%Y-%m-%d")
                    d_idx = tb_dates.index(d_str) if d_str in tb_dates else -1
                    if d_idx != -1:
                        daily_vars.append({
                            "date_idx": d_idx,
                            "time": row['Interval'].strftime("%H:%M"),
                            "var": row['Head_Variance']
                        })
                        
                var_map = {(d["date_idx"], d["time"]): d["var"] for d in daily_vars}
                sorted_vars = sorted(daily_vars, key=lambda x: x["var"])
                surpluses = [x for x in sorted_vars if x["var"] > 0][-30:]
                
                surplus_profiles = []
                for p_key, count in current_profiles.items():
                    if count <= 0: continue
                    if p_key not in profile_active_cache: profile_active_cache[p_key] = get_profile_active_ints(p_key)
                    p_active = profile_active_cache[p_key]
                    for surp in surpluses:
                        if (surp["date_idx"], surp["time"]) in p_active:
                            surplus_profiles.append(p_key)
                            break
                            
                candidates = []
                for s_prof in surplus_profiles:
                    for t_prof in valid_target_profiles:
                        if t_prof[2] != s_prof[2]: continue
                        if t_prof == s_prof: continue
                        if t_prof not in profile_active_cache: profile_active_cache[t_prof] = get_profile_active_ints(t_prof)
                        
                        s_active = profile_active_cache[s_prof]
                        t_active = profile_active_cache[t_prof]
                        
                        score = 0
                        all_ints = set(s_active + t_active)
                        for dt in all_ints:
                            v = var_map.get(dt, 0)
                            new_v = v
                            if dt in s_active: new_v -= 1
                            if dt in t_active: new_v += 1
                            score += abs(v) - abs(new_v)
                        if score > 0:
                            candidates.append((score, s_prof, t_prof))
                            
                candidates.sort(key=lambda x: x[0], reverse=True)
                
                if mode == "fast":
                    if candidates:
                        _, s_prof, t_prof = candidates[0]
                        agent_to_move = current_profile_agents[s_prof].pop()
                        current_profiles[s_prof] -= 1
                        
                        if t_prof not in current_profiles: 
                            current_profiles[t_prof] = 0
                            current_profile_agents[t_prof] = []
                        current_profiles[t_prof] += 1
                        current_profile_agents[t_prof].append(agent_to_move)
                        
                        df_test = build_shifted_df(current_df, agent_to_move, t_prof)
                        res_test = self.core_math_engine(df_forecast, df_test, target_markets, market_hours, tb_dates[0], tb_dates[-1])
                        best_sla = get_overall_sla(res_test)
                        best_res_df = res_test
                        current_df = df_test
                        
                        moves_log[(s_prof, t_prof)] = moves_log.get((s_prof, t_prof), 0) + 1
                        moves_made += 1
                    else:
                        break
                else: 
                    found_improvement = False
                    best_move_sla = best_sla
                    best_s_prof, best_t_prof = None, None
                    best_agent = None
                    best_df_test = None
                    
                    for _, s_prof, t_prof in candidates[:50]:
                        if not current_profile_agents[s_prof]: continue
                        agent_to_move = current_profile_agents[s_prof][-1] # Peek
                        
                        df_test = build_shifted_df(current_df, agent_to_move, t_prof)
                        res_test = self.core_math_engine(df_forecast, df_test, target_markets, market_hours, tb_dates[0], tb_dates[-1])
                        test_sla = get_overall_sla(res_test)
                        
                        if test_sla > best_move_sla + 0.0001:
                            best_move_sla = test_sla
                            best_res_df = res_test
                            found_improvement = True
                            best_s_prof = s_prof
                            best_t_prof = t_prof
                            best_agent = agent_to_move
                            best_df_test = df_test
                            break
                            
                    if found_improvement:
                        current_profile_agents[best_s_prof].remove(best_agent)
                        current_profiles[best_s_prof] -= 1
                        if best_t_prof not in current_profiles: 
                            current_profiles[best_t_prof] = 0
                            current_profile_agents[best_t_prof] = []
                        current_profiles[best_t_prof] += 1
                        current_profile_agents[best_t_prof].append(best_agent)
                        
                        current_df = best_df_test
                        best_sla = best_move_sla
                        moves_log[(best_s_prof, best_t_prof)] = moves_log.get((best_s_prof, best_t_prof), 0) + 1
                        moves_made += 1
                    else:
                        break
                        
            self.lbl_opt_progress.configure(text=f"Optimization Complete! Made {moves_made} optimal moves.")
            self.render_opt_results(moves_log, res_base_df, best_res_df, tb_dates)
            
        except Exception as e:
            self.lbl_opt_progress.configure(text=f"Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if hasattr(self, 'btn_opt_run_fast'): self.btn_opt_run_fast.configure(state="normal")
            if hasattr(self, 'btn_opt_run_deep'): self.btn_opt_run_deep.configure(state="normal")
    def render_opt_results(self, moves_log, base_df, opt_df, tb_dates):
        for w in self.opt_actions_header.winfo_children(): w.destroy()
        for w in self.opt_actions_frame.winfo_children(): w.destroy()
        for w in self.opt_sla_header.winfo_children(): w.destroy()
        for w in self.opt_sla_frame.winfo_children(): w.destroy()
        for w in self.opt_heatmap_frame.winfo_children(): w.destroy()
        
        day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        date_objs = [datetime.strptime(d, "%Y-%m-%d") for d in tb_dates]
        day_of_week_idx = [d.weekday() for d in date_objs]
        
        def get_profile_str(key):
            off_days, start, _ = key
            if not off_days: return f"⏰ {start} Start  |  📅 Off: None"
            off_str = ", ".join([day_names[day_of_week_idx[i]] for i in off_days])
            return f"⏰ {start} Start  |  📅 Off: {off_str}"
            
        def get_sla_color(sla_val):
            if sla_val < 0.70: return "#EF4444"
            elif sla_val < 0.80: return "#F59E0B"
            elif sla_val < 0.81: return "#22C55E"
            else: return "#059669"

        act_widths = [240, 240, 140]
        self.opt_actions_header.configure(fg_color="#1E1E2F", corner_radius=6)
        act_headers = ["Original Schedule Profile", "Optimized Target Profile", "FTE Shift Allocation"]
        
        for col, text in enumerate(act_headers):
            w = ctk.CTkFrame(self.opt_actions_header, width=act_widths[col], height=30, fg_color="transparent")
            w.pack(side="left", fill="y", padx=5)
            w.pack_propagate(False)
            ctk.CTkLabel(w, text=text, font=ctk.CTkFont(weight="bold", size=12), text_color="#FFFFFF").pack(anchor="w", pady=6, padx=5)

        row_idx = 0
        for (s_prof, t_prof), count in moves_log.items():
            if count > 0:
                bg_color = "#F8FAFC" if row_idx % 2 == 0 else "#ffffff"
                row_f = ctk.CTkFrame(self.opt_actions_frame, fg_color=bg_color, corner_radius=6, height=35)
                row_f.pack(fill="x", pady=2)
                row_f.pack_propagate(False)
                
                def inline_label(parent, width, text, color="#0F172A", is_bold=False):
                    w = ctk.CTkFrame(parent, width=width, height=35, fg_color="transparent")
                    w.pack(side="left", fill="y", padx=5)
                    w.pack_propagate(False)
                    ctk.CTkLabel(w, text=text, font=ctk.CTkFont(size=11, weight="bold" if is_bold else "normal"), text_color=color).pack(anchor="w", side="left", padx=5, pady=6)
                
                inline_label(row_f, act_widths[0], get_profile_str(s_prof), "#64748B")
                inline_label(row_f, act_widths[1], get_profile_str(t_prof), "#059669", True)
                
                w_badge = ctk.CTkFrame(row_f, width=act_widths[2], height=35, fg_color="transparent")
                w_badge.pack(side="left", fill="y", padx=5)
                w_badge.pack_propagate(False)
                pill = ctk.CTkFrame(w_badge, fg_color="#F0FDF4", corner_radius=4, border_width=1, border_color="#DCFCE7")
                pill.pack(anchor="w", side="left", padx=5, pady=6)
                ctk.CTkLabel(pill, text=f"Move {count} FTE", text_color="#15803D", font=ctk.CTkFont(weight="bold", size=11)).pack(padx=8, pady=1)
                
                row_idx += 1
                
        if row_idx == 0:
            ctk.CTkLabel(self.opt_actions_frame, text="🎉 Current shifts match your forecast perfectly. No moves recommended.", text_color="#15803D", font=ctk.CTkFont(weight="bold")).pack(pady=20)

        sla_widths = [180, 220, 220]
        self.opt_sla_header.configure(fg_color="#1E1E2F", corner_radius=6)
        sla_headers = ["Date", "Raw Baseline Service Level", "Optimized Simulated Level"]
        
        for col, text in enumerate(sla_headers):
            w = ctk.CTkFrame(self.opt_sla_header, width=sla_widths[col], height=30, fg_color="transparent")
            w.pack(side="left", fill="y", padx=5)
            w.pack_propagate(False)
            ctk.CTkLabel(w, text=text, font=ctk.CTkFont(weight="bold", size=12), text_color="#FFFFFF").pack(anchor="w", pady=6, padx=5)

        def get_daily_sla(df, date_str):
            if df.empty: return 0.0
            day_df = df[df['Interval'].dt.strftime('%Y-%m-%d') == date_str]
            if day_df.empty or day_df['Volume'].sum() == 0: return 0.0
            return np.average(day_df['SLA'], weights=day_df['Volume'])
            
        for i, d_str in enumerate(tb_dates):
            b_sla = get_daily_sla(base_df, d_str)
            o_sla = get_daily_sla(opt_df, d_str)
            bg_color = "#F8FAFC" if i % 2 == 0 else "#ffffff"
            
            row_f = ctk.CTkFrame(self.opt_sla_frame, fg_color=bg_color, corner_radius=6, height=35)
            row_f.pack(fill="x", pady=2)
            row_f.pack_propagate(False)
            
            def inline_metric(parent, width, txt, val_sla):
                w = ctk.CTkFrame(parent, width=width, height=35, fg_color="transparent")
                w.pack(side="left", fill="y", padx=5)
                w.pack_propagate(False)
                ctk.CTkLabel(w, text=txt, font=ctk.CTkFont(weight="bold", size=11), text_color=get_sla_color(val_sla)).pack(anchor="w", side="left", padx=5, pady=6)
            
            w_d = ctk.CTkFrame(row_f, width=sla_widths[0], height=35, fg_color="transparent")
            w_d.pack(side="left", fill="y", padx=5)
            w_d.pack_propagate(False)
            ctk.CTkLabel(w_d, text=d_str, font=ctk.CTkFont(weight="bold", size=11), text_color="#1E293B").pack(anchor="w", side="left", padx=5, pady=6)
            
            inline_metric(row_f, sla_widths[1], f"{b_sla*100:.2f}%", b_sla)
            inline_metric(row_f, sla_widths[2], f"{o_sla*100:.2f}%", o_sla)
            
        b_sla_tot = np.average(base_df['SLA'], weights=base_df['Volume']) if base_df['Volume'].sum() > 0 else 0
        o_sla_tot = np.average(opt_df['SLA'], weights=opt_df['Volume']) if opt_df['Volume'].sum() > 0 else 0
        
        total_f = ctk.CTkFrame(self.opt_sla_frame, fg_color="#F1F5F9", corner_radius=6, height=40)
        total_f.pack(fill="x", pady=(10, 2))
        total_f.pack_propagate(False)
        
        w_t = ctk.CTkFrame(total_f, width=sla_widths[0], height=40, fg_color="transparent")
        w_t.pack(side="left", fill="y", padx=5)
        w_t.pack_propagate(False)
        ctk.CTkLabel(w_t, text="Total Period", font=ctk.CTkFont(weight="bold", size=12), text_color="#0F172A").pack(anchor="w", side="left", padx=5, pady=8)
        
        inline_metric(total_f, sla_widths[1], f"{b_sla_tot*100:.2f}%", b_sla_tot)
        inline_metric(total_f, sla_widths[2], f"{o_sla_tot*100:.2f}%", o_sla_tot)

        self.render_heatmap(opt_df, parent_frame=self.opt_heatmap_frame)





    def setup_ot_tab(self):
        self.tab_ot.configure(fg_color="transparent")
        self.tab_ot.grid_columnconfigure(0, weight=0, minsize=340)
        self.tab_ot.grid_columnconfigure(1, weight=1)
        self.tab_ot.grid_rowconfigure(0, weight=1)

        # --- LEFT CONTROLS CARD ---
        ot_controls = ctk.CTkFrame(self.tab_ot, width=300, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        ot_controls.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        ot_controls.grid_propagate(False)

        ctk.CTkLabel(ot_controls, text="Overtime Recommender", font=ctk.CTkFont(size=16, weight="bold"), text_color="#0F172A").pack(pady=(20, 10))

        ctk.CTkLabel(ot_controls, text="Target Market:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.ot_market = ctk.CTkOptionMenu(ot_controls, values=["None"], fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.ot_market.pack(fill="x", padx=20, pady=2)

        ctk.CTkLabel(ot_controls, text="Date Range (7 Days):", font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748B").pack(anchor="w", padx=20, pady=(10, 2))
        self.ot_start = ctk.CTkOptionMenu(ot_controls, values=["-"], command=self.on_ot_start_change, fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#0F172A", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.ot_start.pack(fill="x", padx=20, pady=2)
         
        self.ot_end = ctk.CTkOptionMenu(ot_controls, values=["-"], state="disabled", fg_color="#F4F6F9", button_color="#E2E8F0", text_color="#A0A0B5", dropdown_fg_color="#ffffff", dropdown_text_color="#0F172A", dropdown_hover_color="#F1F5F9")
        self.ot_end.pack(fill="x", padx=20, pady=(2, 15))

        self.btn_ot_run = ctk.CTkButton(ot_controls, text="⚡ Generate OT Plan", command=lambda: threading.Thread(target=self.run_ot_thread).start(), fg_color="#9333EA", hover_color="#7E22CE", font=ctk.CTkFont(weight="bold"), height=38)
        self.btn_ot_run.pack(fill="x", padx=20, pady=(20, 5))

        self.lbl_ot_progress = ctk.CTkLabel(ot_controls, text="", text_color="#94A3B8", font=ctk.CTkFont(size=12))
        self.lbl_ot_progress.pack(pady=5)
        self.btn_ot_export = ctk.CTkButton(ot_controls, text="📊 Export to Excel", command=self.export_ot_excel, fg_color="#10B981", hover_color="#059669", font=ctk.CTkFont(weight="bold"), height=38, state="disabled")
        self.btn_ot_export.pack(fill="x", padx=20, pady=(10, 5))

        # --- RIGHT OUTPUT PANEL ---
        self.ot_output_frame = ctk.CTkScrollableFrame(self.tab_ot, fg_color="transparent")
        self.ot_output_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)

        # Section 1: OT Actions Grid
        ctk.CTkLabel(self.ot_output_frame, text="Recommended Overtime (1-Hour Blocks)", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A").pack(anchor="w", padx=10, pady=(10, 5))
        self.ot_actions_container = ctk.CTkFrame(self.ot_output_frame, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.ot_actions_container.pack(fill="x", padx=10, pady=5)
        
        self.ot_actions_header = ctk.CTkFrame(self.ot_actions_container, fg_color="transparent", height=38)
        self.ot_actions_header.pack(fill="x", padx=10, pady=(10, 0))
        self.ot_actions_header.pack_propagate(False)
        
        self.ot_actions_frame = ctk.CTkFrame(self.ot_actions_container, fg_color="transparent")
        self.ot_actions_frame.pack(fill="x", padx=10, pady=(0, 10))

        # Section 2: SLA Impact Grid
        ctk.CTkLabel(self.ot_output_frame, text="Daily SLA Impact", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A").pack(anchor="w", padx=10, pady=(20, 5))
        self.ot_sla_container = ctk.CTkFrame(self.ot_output_frame, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#D1D5DB")
        self.ot_sla_container.pack(fill="x", padx=10, pady=5)
        
        self.ot_sla_header = ctk.CTkFrame(self.ot_sla_container, fg_color="transparent", height=38)
        self.ot_sla_header.pack(fill="x", padx=10, pady=(10, 0))
        self.ot_sla_header.pack_propagate(False)
        
        self.ot_sla_frame = ctk.CTkFrame(self.ot_sla_container, fg_color="transparent")
        self.ot_sla_frame.pack(fill="x", padx=10, pady=(0, 10))

    def on_ot_start_change(self, start_date_str):
        try:
            start_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
            end_dt = start_dt + timedelta(days=6)
            end_str = end_dt.strftime("%Y-%m-%d")
            self.ot_end.configure(values=[end_str])
            self.ot_end.set(end_str)
        except:
            pass

    def run_ot_thread(self):
        self.lbl_ot_progress.configure(text="Generating OT Plan...")
        if hasattr(self, 'btn_ot_run'): self.btn_ot_run.configure(state="disabled")
        try:
            target_mkt = self.ot_market.get()
            start_date = self.ot_start.get()
            end_date = self.ot_end.get()
            
            d1 = datetime.strptime(start_date, "%Y-%m-%d")
            d2 = datetime.strptime(end_date, "%Y-%m-%d")
            if d1 > d2:
                self.lbl_ot_progress.configure(text="Error: Start > End Date")
                if hasattr(self, 'btn_ot_run'): self.btn_ot_run.configure(state="normal")
                return

            fct = self.fct_path.get()
            
            if not hasattr(self, 'df_sch_raw') or getattr(self, 'df_sch_raw', None) is None or getattr(self, 'df_sch_raw').empty:
                self.lbl_ot_progress.configure(text="Error: Schedule not loaded")
                if hasattr(self, 'btn_ot_run'): self.btn_ot_run.configure(state="normal")
                return

            market_hours = {}
            for mkt, vars in self.market_vars.items():
                market_hours[mkt] = {
                    "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                    "weekend": (vars["we_o"].get(), vars["we_c"].get())
                }
                
            df_forecast = self.parse_fct(fct)
            df_sch_current = self.df_sch_raw.copy()
            target_markets = [target_mkt]
            
            tb_dates = []
            curr = d1
            while curr <= d2:
                tb_dates.append(curr.strftime("%Y-%m-%d"))
                curr += timedelta(days=1)
                
            self.lbl_ot_progress.configure(text="Calculating baseline SLA...")
            res_base_df = self.core_math_engine(df_forecast, df_sch_current, target_markets, market_hours, tb_dates[0], tb_dates[-1])
            if res_base_df.empty:
                self.lbl_ot_progress.configure(text="No baseline data.")
                if hasattr(self, 'btn_ot_run'): self.btn_ot_run.configure(state="normal")
                return
                
            # Filter failing days
            failing_days = []
            baseline_slas = {}
            for d_str in tb_dates:
                day_df = res_base_df[res_base_df['Interval'].dt.strftime('%Y-%m-%d') == d_str]
                if not day_df.empty and day_df['Volume'].sum() > 0:
                    d_sla = np.average(day_df['SLA'], weights=day_df['Volume'])
                else:
                    d_sla = 0.0
                baseline_slas[d_str] = d_sla
                if d_sla < 0.8:
                    failing_days.append(d_str)

            if not failing_days:
                self.lbl_ot_progress.configure(text="No failing days detected. Target SLA met!")
                self.render_ot_results({}, baseline_slas, baseline_slas, failing_days, tb_dates)
                if hasattr(self, 'btn_ot_run'): self.btn_ot_run.configure(state="normal")
                return
            
            m_pattern = "|".join(target_markets) if target_markets else "XYZ_NO_MATCH"
            df_sch_mod = df_sch_current[df_sch_current['Scheduling Period'].str.contains(m_pattern, na=False, case=False)].copy()
            
            def get_valid_starts(open_str, close_str):
                if open_str == "Closed" or close_str == "Closed": return []
                o_h, o_m = map(int, open_str.split(':'))
                c_h, c_m = map(int, close_str.split(':'))
                return (o_h*60 + o_m, c_h*60 + c_m)

            recommended_ot = {} 
            optimized_slas = baseline_slas.copy()
            current_df = df_sch_current.copy()
            
            for failing_date in failing_days:
                self.lbl_ot_progress.configure(text=f"Optimizing {failing_date}...")
                d_obj = datetime.strptime(failing_date, "%Y-%m-%d")
                mapped_date = d_obj.strftime("%m/%d/%Y")
                is_weekend = d_obj.weekday() >= 5
                mkt_h = market_hours[target_mkt]
                open_str, close_str = mkt_h['weekend'] if is_weekend else mkt_h['weekday']
                
                if open_str == "Closed" or close_str == "Closed": continue
                o_mins, c_mins = get_valid_starts(open_str, close_str)
                
                day_agents_df = df_sch_mod[(df_sch_mod['Date'] == mapped_date) & 
                                           (~df_sch_mod['Shift Assignment'].str.contains('Off', na=False, case=False)) &
                                           (~df_sch_mod['Shift Assignment'].str.contains('Time', na=False, case=False))]
                
                candidates = []
                for idx, row in day_agents_df.iterrows():
                    emp_id = row[self.emp_col]
                    shift_ass = str(row['Shift Assignment'])
                    times = re.findall(r'(\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M)', shift_ass)
                    if len(times) >= 2:
                        try:
                            st_dt = datetime.strptime(times[0], '%m/%d/%Y %I:%M %p')
                            en_dt = datetime.strptime(times[1], '%m/%d/%Y %I:%M %p')
                            skill = "Phone & Chat"
                            st_mins = st_dt.hour*60 + st_dt.minute
                            en_mins = en_dt.hour*60 + en_dt.minute
                            if st_mins >= o_mins and en_mins <= c_mins:
                                candidates.append({
                                    "emp": emp_id,
                                    "st": st_dt,
                                    "en": en_dt,
                                    "st_mins": st_mins,
                                    "en_mins": en_mins,
                                    "ot_pre": 0,
                                    "ot_post": 0,
                                    "skill": skill,
                                    "shift_ass": shift_ass
                                })
                        except:
                            pass
                            
                for step in range(100): # max 100 extensions per day
                    day_res = self.core_math_engine(df_forecast, current_df, target_markets, market_hours, failing_date, failing_date)
                    if day_res.empty: break
                    current_sla = np.average(day_res['SLA'], weights=day_res['Volume']) if day_res['Volume'].sum() > 0 else 0.0
                    
                    if current_sla >= 0.80:
                        optimized_slas[failing_date] = current_sla
                        break
                        
                    vars_col = day_res['Head_Variance']
                    max_deficit_idx = vars_col.idxmax()
                    val = vars_col.at[max_deficit_idx]
                    if val <= 0:
                        optimized_slas[failing_date] = current_sla
                        break
                        
                    int_time = day_res.at[max_deficit_idx, 'Interval']
                    int_mins = int_time.hour*60 + int_time.minute
                    
                    best_move = None
                    for cand in candidates:
                        # PRE-SHIFT OT
                        if cand['st_mins'] > o_mins:
                            increment = 60 if cand['ot_pre'] == 0 else 30
                            test_st_mins = cand['st_mins'] - increment
                            if test_st_mins >= o_mins and test_st_mins <= int_mins:
                                best_move = ("PRE", cand, test_st_mins, increment)
                                break
                        # POST-SHIFT OT
                        if cand['en_mins'] < c_mins:
                            increment = 60 if cand['ot_post'] == 0 else 30
                            test_en_mins = cand['en_mins'] + increment
                            if test_en_mins <= c_mins and test_en_mins > int_mins:
                                best_move = ("POST", cand, test_en_mins, increment)
                                break
                                
                    if best_move:
                        move_type, cand, new_val, added_mins = best_move
                        added_hours = added_mins / 60.0
                        
                        if move_type == "PRE":
                            ot_start_mins = new_val
                            ot_end_mins = cand['st_mins']
                            cand['ot_pre'] += added_mins
                            cand['st_mins'] = new_val
                            cand['st'] = cand['st'].replace(hour=new_val//60, minute=new_val%60)
                        else:
                            ot_start_mins = cand['en_mins']
                            ot_end_mins = new_val
                            cand['ot_post'] += added_mins
                            cand['en_mins'] = new_val
                            cand['en'] = cand['en'].replace(hour=new_val//60, minute=new_val%60)
                            
                        block_s = (ot_start_mins // 60) * 60
                        
                        while block_s < ot_end_mins:
                            block_e = block_s + 60
                            overlap_start = max(block_s, ot_start_mins)
                            overlap_end = min(block_e, ot_end_mins)
                            overlap_hours = (overlap_end - overlap_start) / 60.0
                            
                            blk_s_str = f"{block_s//60:02d}:{block_s%60:02d}"
                            blk_e_str = f"{block_e//60:02d}:{block_e%60:02d}"
                            block_str = f"{blk_s_str} - {blk_e_str}"
                            
                            key = (failing_date, block_str, cand['skill'])
                            if key not in recommended_ot:
                                recommended_ot[key] = 0.0
                            recommended_ot[key] += overlap_hours
                            block_s += 60

                        s_str = f"{mapped_date} {cand['st'].strftime('%I:%M %p')}"
                        e_str = f"{mapped_date} {cand['en'].strftime('%I:%M %p')}"
                        new_ass = f"{s_str} - {e_str} {cand['skill']}"
                        
                        idx_to_replace = current_df[(current_df['Date'] == mapped_date) & (current_df[self.emp_col] == cand['emp'])].index
                        current_df.loc[idx_to_replace, 'Shift Assignment'] = new_ass
                    else:
                        # try candidates that don't cover int_mins but still add OT, strictly optional, but might help
                        # actually if no one can cover it, we can't solve this int. breaking the day loop.
                        break
                
                # final SLA record
                day_res = self.core_math_engine(df_forecast, current_df, target_markets, market_hours, failing_date, failing_date)
                if not day_res.empty:
                    current_sla = np.average(day_res['SLA'], weights=day_res['Volume']) if day_res['Volume'].sum() > 0 else 0.0
                    optimized_slas[failing_date] = current_sla

            self.lbl_ot_progress.configure(text=f"Optimization Complete!")
            self.render_ot_results(recommended_ot, baseline_slas, optimized_slas, failing_days, tb_dates)

        except Exception as e:
            self.lbl_ot_progress.configure(text=f"Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if hasattr(self, 'btn_ot_run'): self.btn_ot_run.configure(state="normal")
            
    def render_ot_results(self, recommended_ot, baseline_slas, optimized_slas, failing_days, tb_dates):
        for w in self.ot_actions_header.winfo_children(): w.destroy()
        for w in self.ot_actions_frame.winfo_children(): w.destroy()
        for w in self.ot_sla_header.winfo_children(): w.destroy()
        for w in self.ot_sla_frame.winfo_children(): w.destroy()
        
        # --- SECTION 1: RECOMMENDED OT BLOCKS ---
        all_blocks = list(set(k[1] for k in recommended_ot.keys() if recommended_ot[k] > 0))
        all_blocks.sort()
        # Enable the export button and build the Excel data frame
        if hasattr(self, 'btn_ot_export'): 
            self.btn_ot_export.configure(state="normal" if all_blocks else "disabled")
            
        export_data = []
        for block in all_blocks:
            row = {"Time Block": block}
            for d_str in tb_dates:
                row[d_str] = recommended_ot.get((d_str, block, "Phone & Chat"), 0.0)
            export_data.append(row)
        self.df_ot_export = pd.DataFrame(export_data)
        
        if not all_blocks:
            ctk.CTkLabel(self.ot_actions_frame, text="🎉 Target SLAs met! No overtime recommendations required.", text_color="#15803D", font=ctk.CTkFont(weight="bold")).pack(pady=20)
        else:
            self.ot_actions_header.configure(fg_color="#1E1E2F", corner_radius=6)
            col_width_block = 150
            col_width_date = 100
            
            w0 = ctk.CTkFrame(self.ot_actions_header, width=col_width_block, height=30, fg_color="transparent")
            w0.pack(side="left", fill="y", padx=5)
            w0.pack_propagate(False)
            ctk.CTkLabel(w0, text="Time Block", font=ctk.CTkFont(weight="bold", size=12), text_color="#FFFFFF").pack(anchor="w", pady=6, padx=5)
            
            for date_str in tb_dates:
                w = ctk.CTkFrame(self.ot_actions_header, width=col_width_date, height=30, fg_color="transparent")
                w.pack(side="left", fill="y", padx=5)
                w.pack_propagate(False)
                # Format to short date (e.g., "11 Jun")
                fmt_date = datetime.strptime(date_str, "%Y-%m-%d").strftime("%d %b")
                ctk.CTkLabel(w, text=fmt_date, font=ctk.CTkFont(weight="bold", size=12), text_color="#FFFFFF").pack(anchor="center", pady=6, padx=5)

            for row_idx, block in enumerate(all_blocks):
                bg_color = "#F8FAFC" if row_idx % 2 == 0 else "#ffffff"
                row_f = ctk.CTkFrame(self.ot_actions_frame, fg_color=bg_color, corner_radius=6, height=35)
                row_f.pack(fill="x", pady=2)
                row_f.pack_propagate(False)
                
                w0 = ctk.CTkFrame(row_f, width=col_width_block, height=35, fg_color="transparent")
                w0.pack(side="left", fill="y", padx=5)
                w0.pack_propagate(False)
                ctk.CTkLabel(w0, text=f"🕒 {block}", font=ctk.CTkFont(weight="bold", size=11), text_color="#1E293B").pack(anchor="w", side="left", padx=5, pady=6)
                
                for date_str in tb_dates:
                    w = ctk.CTkFrame(row_f, width=col_width_date, height=35, fg_color="transparent")
                    w.pack(side="left", fill="y", padx=5)
                    w.pack_propagate(False)
                    
                    key = (date_str, block, "Phone & Chat")
                    hours = recommended_ot.get(key, 0.0)
                    
                    if hours > 0:
                        # Purple SaaS badge for OT hours
                        pill = ctk.CTkFrame(w, fg_color="#F3E8FF", corner_radius=4, border_width=1, border_color="#E9D5FF")
                        pill.pack(anchor="center", expand=True, padx=5, pady=6)
                        ctk.CTkLabel(pill, text=f"{hours:.1f} FTE", text_color="#7E22CE", font=ctk.CTkFont(weight="bold", size=11)).pack(padx=8, pady=1)
                    else:
                        ctk.CTkLabel(w, text="-", text_color="#94A3B8").pack(anchor="center", pady=6)
        
        # --- SECTION 2: SLA IMPACT ---
        sla_widths = [180, 220, 220]
        self.ot_sla_header.configure(fg_color="#1E1E2F", corner_radius=6)
        sla_headers = ["Failing Date", "Baseline SLA (Before OT)", "Projected SLA (After OT)"]
        
        for col, text in enumerate(sla_headers):
            w = ctk.CTkFrame(self.ot_sla_header, width=sla_widths[col], height=30, fg_color="transparent")
            w.pack(side="left", fill="y", padx=5)
            w.pack_propagate(False)
            ctk.CTkLabel(w, text=text, font=ctk.CTkFont(weight="bold", size=12), text_color="#FFFFFF").pack(anchor="w", pady=6, padx=5)

        def get_sla_color(sla_val):
            if sla_val < 0.70: return "#EF4444"
            elif sla_val < 0.80: return "#F59E0B"
            elif sla_val < 0.81: return "#22C55E"
            else: return "#059669"

        if not failing_days:
            ctk.CTkLabel(self.ot_sla_frame, text="All dates already meet SLA targets.", text_color="#64748B").pack(pady=10)
        else:
            for i, d_str in enumerate(failing_days):
                b_sla = baseline_slas.get(d_str, 0.0)
                o_sla = optimized_slas.get(d_str, b_sla)
                bg_color = "#F8FAFC" if i % 2 == 0 else "#ffffff"
                
                row_f = ctk.CTkFrame(self.ot_sla_frame, fg_color=bg_color, corner_radius=6, height=35)
                row_f.pack(fill="x", pady=2)
                row_f.pack_propagate(False)
                
                def inline_metric(parent, width, txt, val_sla):
                    w = ctk.CTkFrame(parent, width=width, height=35, fg_color="transparent")
                    w.pack(side="left", fill="y", padx=5)
                    w.pack_propagate(False)
                    ctk.CTkLabel(w, text=txt, font=ctk.CTkFont(weight="bold", size=11), text_color=get_sla_color(val_sla)).pack(anchor="w", side="left", padx=5, pady=6)
                
                w_d = ctk.CTkFrame(row_f, width=sla_widths[0], height=35, fg_color="transparent")
                w_d.pack(side="left", fill="y", padx=5)
                w_d.pack_propagate(False)
                ctk.CTkLabel(w_d, text=d_str, font=ctk.CTkFont(weight="bold", size=11), text_color="#1E293B").pack(anchor="w", side="left", padx=5, pady=6)
                
                inline_metric(row_f, sla_widths[1], f"{b_sla*100:.2f}%", b_sla)
                inline_metric(row_f, sla_widths[2], f"{o_sla*100:.2f}%", o_sla)


if __name__ == "__main__":
    app = WFMApp()
    app.mainloop()
