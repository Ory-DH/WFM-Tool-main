import os
import re
import math
import threading
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import filedialog, messagebox
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class DashboardApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("WFM Dashboard")
        self.geometry("1200x800")
        self.withdraw()
        self.grid_columnconfigure(0, weight=0, minsize=260)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.configure(fg_color="#F4F6F9")
        main_font = ctk.CTkFont(family="Segoe UI", size=13)
        bold_font = ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        h1_font = ctk.CTkFont(family="Segoe UI", size=22, weight="bold")

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color="#1E1E2F")
        self.sidebar_frame.grid(row=0, column=0, sticky="ns")
        self.sidebar_frame.grid_propagate(False)
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="WFM Dashboard", font=h1_font, text_color="#FFFFFF")
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30,30), sticky="w")

        # Data Hub
        ctk.CTkLabel(self.sidebar_frame, text="DATA HUB", font=ctk.CTkFont(size=11, weight="bold"), text_color="#8B8B9E").grid(row=1, column=0, padx=20, pady=(0,5), sticky="w")
        self.btn_fct = ctk.CTkButton(self.sidebar_frame, text="📁 Upload Forecast", command=self.load_fct, fg_color="#2A2A3C", hover_color="#3A3A5A", text_color="#FFFFFF", anchor="w")
        self.btn_fct.grid(row=2, column=0, padx=15, pady=(0,5), sticky="ew")
        self.fct_path = ctk.StringVar()
        self.fct_status = ctk.StringVar(value="❌ No forecast")
        self.lbl_fct = ctk.CTkLabel(self.sidebar_frame, textvariable=self.fct_status, font=ctk.CTkFont(size=11), text_color="#A0A0B5")
        self.lbl_fct.grid(row=3, column=0, padx=20, pady=(0,15), sticky="w")
        self.btn_sch = ctk.CTkButton(self.sidebar_frame, text="📁 Upload Schedules", command=self.load_sch, fg_color="#2A2A3C", hover_color="#3A3A5A", text_color="#FFFFFF", anchor="w")
        self.btn_sch.grid(row=4, column=0, padx=15, pady=(0,5), sticky="ew")
        self.sch_status = ctk.StringVar(value="❌ No schedules")
        self.lbl_sch = ctk.CTkLabel(self.sidebar_frame, textvariable=self.sch_status, font=ctk.CTkFont(size=11), text_color="#A0A0B5")
        self.lbl_sch.grid(row=5, column=0, padx=20, pady=(0,10), sticky="w")

        # Config
        self.sidebar_frame.grid_rowconfigure(6, weight=1)
        ctk.CTkFrame(self.sidebar_frame, fg_color="transparent").grid(row=6, column=0)
        ctk.CTkLabel(self.sidebar_frame, text="SIMULATION CONFIG", font=ctk.CTkFont(size=11, weight="bold"), text_color="#8B8B9E").grid(row=7, column=0, padx=20, pady=(0,5), sticky="w")
        ctk.CTkLabel(self.sidebar_frame, text="Target Markets:", font=main_font, text_color="#FFFFFF").grid(row=8, column=0, padx=20, sticky="w")
        self.market_checkboxes = {}
        mkt_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        mkt_frame.grid(row=9, column=0, padx=15, pady=(0,10), sticky="ew")
        mkt_frame.grid_columnconfigure((0,1), weight=1)
        for i, m in enumerate(["FR", "UK", "ES", "IT"]):
            var = ctk.BooleanVar(master=self, value=True)
            chk = ctk.CTkCheckBox(mkt_frame, text=m, variable=var, text_color="#FFFFFF")
            chk.grid(row=i//2, column=i%2, padx=5, pady=5, sticky="w")
            self.market_checkboxes[m] = var
        ctk.CTkLabel(self.sidebar_frame, text="Date Range:", font=main_font, text_color="#FFFFFF").grid(row=10, column=0, padx=20, sticky="w")
        date_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        date_frame.grid(row=11, column=0, padx=15, pady=(0,10), sticky="ew")
        date_frame.grid_columnconfigure(0, weight=1)
        self.opt_date_start = ctk.CTkOptionMenu(date_frame, values=["Start Date"], command=self.on_main_start_change, fg_color="#2A2A3C", button_color="#3A3A5A", text_color="#FFFFFF")
        self.opt_date_start.grid(row=0, column=0, pady=(0,5), sticky="ew")
        self.opt_date_end = ctk.CTkOptionMenu(date_frame, values=["End Date"], state="disabled", fg_color="#2A2A3C", button_color="#3A3A5A", text_color="#A0A0B5")
        self.opt_date_end.grid(row=1, column=0, sticky="ew")
        self.chk_backoffice = ctk.CTkCheckBox(self.sidebar_frame, text="Include Backoffice", text_color="#FFFFFF")
        self.chk_backoffice.grid(row=12, column=0, padx=20, pady=(5,15), sticky="w")
        self.btn_config = ctk.CTkButton(self.sidebar_frame, text="⚙️ Market Constraints", command=self.open_market_config, fg_color="transparent", border_width=1, border_color="#A0A0B5", text_color="#FFFFFF", hover_color="#3A3A5A", height=35)
        self.btn_config.grid(row=13, column=0, padx=15, pady=(0,10), sticky="ew")
        self.btn_run = ctk.CTkButton(self.sidebar_frame, text="▶ Run SLA Outlook", command=self.run_simulation, fg_color="#4CAF50", hover_color="#45a049", font=bold_font, height=40)
        self.btn_run.grid(row=14, column=0, padx=15, pady=(0,20), sticky="sew")

        # Main content (only Dashboard)
        self.tab_dashboard = ctk.CTkFrame(self, fg_color="transparent")
        self.tab_dashboard.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.setup_dashboard_tab()
        self.init_market_vars()
        self.update_idletasks()
        self.after(50, self.deiconify)

    # ---- Dashboard UI ----
    def setup_dashboard_tab(self):
        self.tab_dashboard.grid_columnconfigure(0, weight=3)
        self.tab_dashboard.grid_columnconfigure(1, weight=1)
        self.tab_dashboard.grid_rowconfigure(2, weight=1)
        self.kpi_frame = ctk.CTkFrame(self.tab_dashboard, fg_color="transparent")
        self.kpi_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=5, pady=(0,0))
        self.kpi_frame.grid_columnconfigure((0,1,2), weight=1)
        self.kpi_card_1 = ctk.CTkFrame(self.kpi_frame, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.kpi_card_1.grid(row=0, column=0, sticky="ew", padx=5)
        ctk.CTkLabel(self.kpi_card_1, text="PREDICTED WEEKLY SLA", text_color="#64748B", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=(12,0))
        self.lbl_kpi_sla = ctk.CTkLabel(self.kpi_card_1, text="--%", font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_kpi_sla.pack(pady=(2,12))
        self.kpi_card_2 = ctk.CTkFrame(self.kpi_frame, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.kpi_card_2.grid(row=0, column=1, sticky="ew", padx=5)
        ctk.CTkLabel(self.kpi_card_2, text="TOTAL INBOUND (PHONE)", text_color="#64748B", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=(12,0))
        self.lbl_kpi_phone_vol = ctk.CTkLabel(self.kpi_card_2, text="--", font=ctk.CTkFont(size=28, weight="bold"), text_color="#0F172A")
        self.lbl_kpi_phone_vol.pack(pady=(2,12))
        self.kpi_card_3 = ctk.CTkFrame(self.kpi_frame, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.kpi_card_3.grid(row=0, column=2, sticky="ew", padx=5)
        ctk.CTkLabel(self.kpi_card_3, text="TOTAL INBOUND (CHAT)", text_color="#64748B", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=(12,0))
        self.lbl_kpi_chat_vol = ctk.CTkLabel(self.kpi_card_3, text="--", font=ctk.CTkFont(size=28, weight="bold"), text_color="#0F172A")
        self.lbl_kpi_chat_vol.pack(pady=(2,12))
        self.lbl_main_title = ctk.CTkLabel(self.tab_dashboard, text="SLA Heatmap Outlook (Aggregated to 30m)", font=ctk.CTkFont(size=15, weight="bold"), text_color="#0F172A")
        self.lbl_main_title.grid(row=1, column=0, sticky="w", padx=10, pady=(12,4))
        self.btn_export_pdf = ctk.CTkButton(self.tab_dashboard, text="📄 Export to PDF", command=self.export_heatmap_pdf, fg_color="#3B82F6", hover_color="#2563EB", font=ctk.CTkFont(weight="bold", size=12), width=130, height=28)
        self.btn_export_pdf.grid(row=1, column=1, sticky="e", padx=10, pady=(12,4))
        self.plot_frame = ctk.CTkFrame(self.tab_dashboard, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.plot_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0,10))
        self.side_summary_frame = ctk.CTkFrame(self.tab_dashboard, width=220, fg_color="#ffffff", corner_radius=6, border_width=1, border_color="#D1D5DB")
        self.side_summary_frame.grid(row=2, column=1, sticky="nsew", padx=10, pady=(0,10))
        self.side_summary_frame.grid_propagate(False)
        lbl_side_title = ctk.CTkLabel(self.side_summary_frame, text="Daily SLA Trends", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A")
        lbl_side_title.pack(anchor="w", padx=15, pady=15)
        self.scroll_summary = ctk.CTkScrollableFrame(self.side_summary_frame, fg_color="transparent")
        self.scroll_summary.pack(fill="both", expand=True, padx=5, pady=5)
        lbl_empty = ctk.CTkLabel(self.scroll_summary, text="No simulation results yet.", text_color="gray")
        lbl_empty.pack(pady=40)

    # ---- Market Vars ----
    def init_market_vars(self):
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
            lbl.pack(anchor="w", padx=20, pady=(20,10))
            markets_frame = ctk.CTkFrame(self.market_settings_window, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#e0e0e0")
            markets_frame.pack(fill="both", expand=True, padx=20, pady=(0,20))
            headers = ["Market", "Wkdy Open", "Wkdy Close", "Wknd Open", "Wknd Close", "Phone AHT", "Chat AHT", "Chat Conc", "Occ (%)", "Abs(%)", "Vol Mod(%)"]
            for col, text in enumerate(headers):
                ctk.CTkLabel(markets_frame, text=text, font=ctk.CTkFont(weight="bold", size=12)).grid(row=0, column=col, padx=8, pady=10)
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
                ctk.CTkEntry(markets_frame, textvariable=mvars["abs_mod"], width=65).grid(row=row_idx, column=9, padx=6)
                ctk.CTkEntry(markets_frame, textvariable=mvars["vol_mod"], width=65).grid(row=row_idx, column=10, padx=6)
        else:
            self.market_settings_window.focus()

    def on_main_start_change(self, start_date_str):
        try:
            st = datetime.strptime(start_date_str, "%Y-%m-%d")
            end = st + timedelta(days=6)
            end_str = end.strftime("%Y-%m-%d")
            self.opt_date_end.configure(values=[end_str])
            self.opt_date_end.set(end_str)
        except Exception:
            pass

    def export_heatmap_pdf(self):
        if not hasattr(self, 'dashboard_fig') or self.dashboard_fig is None:
            messagebox.showwarning("Warning", "No heatmap generated yet. Please run the simulation first.")
            return
        filepath = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")], title="Save Heatmap as PDF")
        if filepath:
            self.dashboard_fig.savefig(filepath, bbox_inches='tight')
            messagebox.showinfo("Success", f"Heatmap exported successfully to:\n{filepath}")

    # ---- File Handling ----
    def load_fct(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls")])
        if file_path:
            self.fct_path.set(file_path)
            if hasattr(self, 'fct_status'): self.fct_status.set("✅ Forecast Loaded")

    def load_sch(self):
        file_paths = filedialog.askopenfilenames(filetypes=[("Text/CSV Files", "*.txt *.csv")])
        if file_paths:
            self.sch_paths = list(file_paths)
            if hasattr(self, 'sch_status'): self.sch_status.set(f"✅ {len(self.sch_paths)} Schedules Loaded")
            try:
                dfs_sch = []
                for sp in self.sch_paths:
                    dfs_sch.append(self.parse_verint_schedule(sp))
                self.df_sch_raw = pd.concat(dfs_sch, ignore_index=True)
                self.update_date_menus()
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
            self.opt_date_start.configure(values=dates)
            self.opt_date_start.set(dates[0])
            self.on_main_start_change(dates[0])

    # ---- Parsing & Math ----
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
            if not (is_phone or is_chat or is_email): continue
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
                        if active_chn == "Backoffice": active_chn = "Phone"
                        key = (mkt, active_chn, current)
                        supply[key] = supply.get(key, 0.0) + 1.0
                current = interval_end
        return pd.DataFrame([
            {'Market': k[0], 'Channel': k[1], 'Interval': k[2], 'FTE': v}
            for k, v in supply.items()
        ])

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
            if agents > intensity + 300:
                return agents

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
        fct = self.fct_path.get()
        if not fct or not self.sch_paths:
            messagebox.showwarning("Warning", "Please load both forecast and schedule files.")
            return
        try:
            target_markets = [m for m, var in self.market_checkboxes.items() if var.get()]
            market_hours = {}
            for mkt, vars in self.market_vars.items():
                market_hours[mkt] = {
                    "weekday": (vars["wd_o"].get(), vars["wd_c"].get()),
                    "weekend": (vars["we_o"].get(), vars["we_c"].get())
                }
            start_d = self.opt_date_start.get().strip()
            end_d = self.opt_date_end.get().strip()
            if start_d == "Select Schedule" or end_d == "Select Schedule" or not start_d or not end_d:
                messagebox.showwarning("Warning", "Please load schedule file(s) first and select a date range.")
                return
            start_dt = datetime.strptime(start_d, "%Y-%m-%d")
            end_dt = datetime.strptime(end_d, "%Y-%m-%d")
            if (end_dt - start_dt).days < 0:
                messagebox.showerror("Error", "Start Date must be before or equal to End Date.")
                return
            if (end_dt - start_dt).days >= 7:
                messagebox.showwarning("Warning", "Maximum date range is 7 days.")
                return

            df_forecast = self.parse_fct(fct)
            dfs_sch = []
            for sp in self.sch_paths:
                dfs_sch.append(self.parse_verint_schedule(sp))
            df_sch_raw = pd.concat(dfs_sch, ignore_index=True)

            df_merged = self.core_math_engine(df_forecast, df_sch_raw, target_markets, market_hours, start_d, end_d)
            if df_merged.empty:
                messagebox.showerror("Parse Null", "One of the files resulted in zero valid records parsed after filtering.")
                return

            df_merged['Market_Channel'] = df_merged['Market'] + " " + df_merged['Channel']
            df_overall = df_merged.copy()
            df_overall['Channel'] = 'Overall'
            df_overall['Market_Channel'] = df_overall['Market'] + " Overall"
            df_extended = pd.concat([df_merged, df_overall], ignore_index=True)
            df_extended['Date_Label'] = df_extended['Interval'].dt.strftime('%Y-%m-%d')  # <-- ADD THIS LINE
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
                    lbl_date.pack(anchor="w", padx=10, pady=(6,2))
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

            total_vol = df_merged['Volume'].sum()
            phone_vol = df_merged[df_merged['Channel'] == 'Phone']['Volume'].sum()
            chat_vol = df_merged[df_merged['Channel'] == 'Chat']['Volume'].sum()
            avg_sla = np.average(df_merged['SLA'], weights=df_merged['Volume']) if total_vol > 0 else df_merged['SLA'].mean()
            self.lbl_kpi_sla.configure(text=f"{avg_sla * 100:.1f}%", text_color="#4CAF50" if avg_sla >= 0.8 else "#F44336")
            self.lbl_kpi_phone_vol.configure(text=f"{int(phone_vol):,}")
            self.lbl_kpi_chat_vol.configure(text=f"{int(chat_vol):,}")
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
        self.dashboard_fig = fig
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
            ax.set_xlim(-2.3, data_cols)
            ax.set_ylim(data_rows + 1.8, -4.5)
            ax.axis('off')
            mkt_label = "Overall"
            rect = plt.Rectangle((-2.3, -3.8), data_cols + 2.3, 1.2, facecolor='#1E1E2F', edgecolor='white', lw=1)
            ax.add_patch(rect)
            ax.text(-2.1, -3.2, f"{mkt_label} {chn}", color='white', fontweight='bold', ha='left', va='center', fontsize=12)
            rect = plt.Rectangle((-2.3, -1.5), 1.8, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
            ax.add_patch(rect)
            ax.text(-1.4, -1, 'Weekday', color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
            for j, d in enumerate(dates):
                wd = df_c[df_c['Date_Str'] == d]['Weekday'].iloc[0]
                rect = plt.Rectangle((j-0.5, -1.5), 1, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
                ax.add_patch(rect)
                ax.text(j, -1, wd.upper(), color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
            rect = plt.Rectangle((-2.3, -0.5), 1.8, 1, facecolor='#F4F6F9', edgecolor='white', lw=1)
            ax.add_patch(rect)
            ax.text(-1.4, 0, 'Time / Date', color='#64748B', fontweight='bold', ha='center', va='center', fontsize=9)
            for j, d in enumerate(dates):
                rect = plt.Rectangle((j-0.5, -0.5), 1, 1, facecolor='#2A2A3C', edgecolor='white', lw=1)
                ax.add_patch(rect)
                ax.text(j, 0, d, color='white', fontweight='bold', ha='center', va='center', fontsize=10)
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

if __name__ == "__main__":
    app = DashboardApp()
    app.mainloop()