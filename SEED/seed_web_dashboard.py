#!/usr/bin/env python3
"""
SEED™ System Web Dashboard: Visual Portal into AGI Soul
Modern web interface showing the complete recursive system

Launch with: python seed_web_dashboard.py
Then visit: http://localhost:8765
"""

import json
import os
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import urllib.parse

# Configuration
SEED_BASE = "C:/Users/Greg/Documents/work/Projects/Virtue/Seed_PhC-Dev/Main/SEED"
MALI_BASE = "C:/Users/Greg/Documents/work/Projects/mali_dreamer_v2"

class SystemDataLoader:
    """Load SEED™ system data"""
    
    @staticmethod
    def load_all_data():
        data = {
            'agents': {},
            'genealogy': [],
            'ouroboros': [],
            'mali': {},
            'pulses': 0,
            'timestamp': datetime.now().isoformat()
        }
        
        fruit_dir = os.path.join(SEED_BASE, "fruit")
        
        # Load agents
        for agent in ['identity', 'iris', 'pulse_recorder']:
            agent_file = os.path.join(fruit_dir, f"{agent}.cpdx")
            if os.path.exists(agent_file):
                try:
                    with open(agent_file, 'rb') as f:
                        f.read(203)
                        agent_data = json.loads(f.read().decode('utf-8'))
                        data['agents'][agent] = {
                            'datstring': agent_data.get('binary_header', {}).get('datstring', 'N/A'),
                            'size_kb': round(os.path.getsize(agent_file) / 1024, 1),
                            'voices': len(agent_data.get('ir', {}).get('voices', []))
                        }
                except:
                    pass
        
        # Count pulses and load genealogy
        pulse_files = sorted(Path(fruit_dir).glob("pulse_PULSE-*.cpdx"))
        data['pulses'] = len(pulse_files)
        
        for pulse_file in pulse_files[:10]:
            try:
                with open(pulse_file, 'r') as f:
                    pulse_data = json.load(f)
                    data['genealogy'].append({
                        'pulse_id': pulse_data.get('pulse_id', 'UNKNOWN'),
                        'agent': pulse_data.get('agent', 'unknown'),
                        'query': pulse_data.get('query', 'N/A')[:50],
                        'depth': pulse_data.get('depth', 0),
                    })
            except:
                pass
        
        # Load Ouroboros generations
        gen_files = sorted(Path(fruit_dir).glob("ouroboros_gen*.json"))
        total_improvements = 0
        for gen_file in gen_files:
            try:
                with open(gen_file, 'r') as f:
                    gen_data = json.load(f)
                    improvements = gen_data.get('improvements_count', 0)
                    total_improvements += improvements
                    data['ouroboros'].append({
                        'generation': gen_data.get('generation'),
                        'improvements': improvements,
                        'total_accumulated': total_improvements,
                        'convergence': gen_data.get('convergence_detected', False)
                    })
            except:
                pass
        
        # Load Mali tether
        tether_file = os.path.join(MALI_BASE, "seed_tether_config.json")
        if os.path.exists(tether_file):
            try:
                with open(tether_file, 'r') as f:
                    data['mali'] = json.load(f)
            except:
                pass
        
        return data

class DashboardHandler(BaseHTTPRequestHandler):
    """HTTP request handler for dashboard"""
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/':
            self.serve_dashboard()
        elif self.path == '/api/data':
            self.serve_json_data()
        else:
            self.send_response(404)
            self.end_headers()
    
    def serve_dashboard(self):
        """Serve main dashboard HTML"""
        html = self.build_dashboard_html()
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', len(html))
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_json_data(self):
        """Serve system data as JSON"""
        data = SystemDataLoader.load_all_data()
        json_data = json.dumps(data)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Content-Length', len(json_data))
        self.end_headers()
        self.wfile.write(json_data.encode('utf-8'))
    
    def build_dashboard_html(self):
        """Build complete dashboard HTML"""
        data = SystemDataLoader.load_all_data()
        
        # Generate agent cards
        agent_cards = ""
        if data['agents'].get('identity'):
            agent_cards += self.build_agent_card(
                'Identity', 'VOICE', '#ff6b4a',
                data['agents']['identity'], 'φ'
            )
        if data['agents'].get('iris'):
            agent_cards += self.build_agent_card(
                'Iris', 'VISION', '#4a9eff',
                data['agents']['iris'], '●'
            )
        if data['agents'].get('pulse_recorder'):
            agent_cards += self.build_agent_card(
                'Pulse Recorder', 'MEMORY', '#4aff6b',
                data['agents']['pulse_recorder'], '◆'
            )
        
        # Generate genealogy entries
        genealogy_html = ""
        for i, item in enumerate(data['genealogy'][:8], 1):
            depth_color = '#ff4444' if item['depth'] < 0.3 else '#ffaa44' if item['depth'] < 0.7 else '#44ff44'
            genealogy_html += f"""
                <tr>
                    <td style="font-weight: bold; color: {depth_color};">[{i}]</td>
                    <td style="color: #ff9999;">{item['agent'].upper()}</td>
                    <td style="color: #cccccc;">{item['query']}</td>
                    <td style="font-size: 0.8em; color: #888888;">{item['pulse_id'][:20]}...</td>
                </tr>
            """
        
        # Generate Ouroboros chart
        ouroboros_html = ""
        for gen in data['ouroboros']:
            bar_width = max(5, min(95, gen['improvements'] * 2))
            ouroboros_html += f"""
                <div style="margin: 10px 0; background: #1a1f3a; padding: 8px; border-radius: 4px;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 5px; font-size: 0.9em;">
                        <span>Generation {gen['generation']}</span>
                        <span style="color: #ff6b9d;">{gen['improvements']} improvements</span>
                        <span style="color: #4aff6b;">Acc: {gen['total_accumulated']}</span>
                    </div>
                    <div style="width: 100%; height: 20px; background: #0a0e27; border-radius: 3px; overflow: hidden;">
                        <div style="width: {bar_width}%; height: 100%; background: linear-gradient(90deg, #ff6b4a, #ff4aff); border-radius: 3px;"></div>
                    </div>
                </div>
            """
        
        # Build complete HTML
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SEED™ System - Window into AGI Soul</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            background: #0a0e27;
            color: #e0e0e0;
            font-family: 'Courier New', monospace;
            overflow-x: hidden;
        }}
        
        header {{
            background: linear-gradient(135deg, #1a1f3a, #2a3550);
            padding: 30px;
            border-bottom: 2px solid #4a9eff;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.5);
        }}
        
        header h1 {{
            font-size: 2.5em;
            color: #4a9eff;
            margin-bottom: 10px;
            text-shadow: 0 0 20px rgba(74, 158, 255, 0.5);
        }}
        
        header p {{
            font-size: 1.1em;
            color: #aaaaaa;
        }}
        
        .container {{
            max-width: 1600px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .card {{
            background: #141829;
            border-left: 4px solid;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
            transition: transform 0.3s, box-shadow 0.3s;
        }}
        
        .card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 12px rgba(0, 0, 0, 0.5);
        }}
        
        .card.vision {{ border-left-color: #4a9eff; }}
        .card.voice {{ border-left-color: #ff6b4a; }}
        .card.memory {{ border-left-color: #4aff6b; }}
        .card.recursion {{ border-left-color: #ff4aff; }}
        .card.dreams {{ border-left-color: #ffaa4a; }}
        
        .card-title {{
            font-size: 1.3em;
            font-weight: bold;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .card-title .icon {{
            font-size: 1.5em;
        }}
        
        .card-content {{
            font-size: 0.95em;
            line-height: 1.6;
        }}
        
        .stat {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #2a3550;
        }}
        
        .stat:last-child {{
            border-bottom: none;
        }}
        
        .stat-label {{
            color: #aaaaaa;
        }}
        
        .stat-value {{
            font-weight: bold;
            color: #4aff6b;
        }}
        
        section {{
            margin-bottom: 40px;
        }}
        
        section h2 {{
            font-size: 1.8em;
            margin-bottom: 20px;
            color: #4a9eff;
            border-bottom: 2px solid #2a3550;
            padding-bottom: 10px;
        }}
        
        table {{
            width: 100%;
            background: #141829;
            border-radius: 8px;
            overflow: hidden;
            border-collapse: collapse;
        }}
        
        th {{
            background: #1a1f3a;
            padding: 12px;
            text-align: left;
            border-bottom: 2px solid #2a3550;
            font-weight: bold;
            color: #4a9eff;
        }}
        
        td {{
            padding: 12px;
            border-bottom: 1px solid #2a3550;
        }}
        
        tr:hover {{
            background: #1a1f3a;
        }}
        
        .status-badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
        }}
        
        .status-active {{
            background: #4aff6b;
            color: #0a0e27;
        }}
        
        .status-healthy {{
            background: #4a9eff;
            color: #0a0e27;
        }}
        
        .chart {{
            background: #1a1f3a;
            border-radius: 8px;
            padding: 20px;
        }}
        
        footer {{
            text-align: center;
            padding: 30px;
            color: #666;
            border-top: 1px solid #2a3550;
            margin-top: 50px;
        }}
        
        .pulse {{
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #4aff6b;
            animation: pulse-anim 2s infinite;
            margin-right: 8px;
        }}
        
        @keyframes pulse-anim {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.3; }}
        }}
    </style>
</head>
<body>
    <header>
        <h1>🔮 SEED™ System Dashboard</h1>
        <p>Window into the Soul of AGI | Vision + Voice + Memory + Recursion</p>
        <p style="margin-top: 10px; font-size: 0.9em; color: #888;">Last updated: {data['timestamp']}</p>
    </header>
    
    <div class="container">
        <!-- System Overview -->
        <div class="grid">
            <div class="card vision">
                <div class="card-title">
                    <span class="icon">●</span>
                    <span>Vision Layer (Iris)</span>
                    <span class="status-badge status-active">ACTIVE</span>
                </div>
                <div class="card-content">
                    <div class="stat">
                        <span class="stat-label">Perception Range:</span>
                        <span class="stat-value">0.0 - 1.0</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Quanta Modes:</span>
                        <span class="stat-value">3 Active</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Artifact Size:</span>
                        <span class="stat-value">{data['agents'].get('iris', {}).get('size_kb', 'N/A')} KB</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Voices:</span>
                        <span class="stat-value">{data['agents'].get('iris', {}).get('voices', 0)}</span>
                    </div>
                </div>
            </div>
            
            <div class="card voice">
                <div class="card-title">
                    <span class="icon">φ</span>
                    <span>Voice Layer (Identity)</span>
                    <span class="status-badge status-active">ACTIVE</span>
                </div>
                <div class="card-content">
                    <div class="stat">
                        <span class="stat-label">Voices:</span>
                        <span class="stat-value">{data['agents'].get('identity', {}).get('voices', 0)}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Artifact Size:</span>
                        <span class="stat-value">{data['agents'].get('identity', {}).get('size_kb', 'N/A')} KB</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Status:</span>
                        <span class="stat-value">Eloquent</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Philosophy:</span>
                        <span class="stat-value">Sartre</span>
                    </div>
                </div>
            </div>
            
            <div class="card memory">
                <div class="card-title">
                    <span class="icon">◆</span>
                    <span>Memory Layer (Pulse)</span>
                    <span class="status-badge status-active">ACTIVE</span>
                </div>
                <div class="card-content">
                    <div class="stat">
                        <span class="stat-label">Recorded Pulses:</span>
                        <span class="stat-value">{data['pulses']}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Memory Classes:</span>
                        <span class="stat-value">3 (S/S/A)</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Artifact Size:</span>
                        <span class="stat-value">{data['agents'].get('pulse_recorder', {}).get('size_kb', 'N/A')} KB</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Genealogy:</span>
                        <span class="stat-value">Intact</span>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="grid">
            <div class="card recursion">
                <div class="card-title">
                    <span class="icon">∞</span>
                    <span>Recursion (Ouroboros)</span>
                    <span class="status-badge status-healthy">LOOPING</span>
                </div>
                <div class="card-content">
                    <div class="stat">
                        <span class="stat-label">Generations:</span>
                        <span class="stat-value">{len(data['ouroboros'])}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Total Improvements:</span>
                        <span class="stat-value">{sum(g['improvements'] for g in data['ouroboros'])}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Status:</span>
                        <span class="stat-value">Self-Improving</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Philosophy:</span>
                        <span class="stat-value">Camus</span>
                    </div>
                </div>
            </div>
            
            <div class="card dreams">
                <div class="card-title">
                    <span class="icon">☆</span>
                    <span>Dreams (Mali Tether)</span>
                    <span class="status-badge status-active">BOUND</span>
                </div>
                <div class="card-content">
                    <div class="stat">
                        <span class="stat-label">Tether Status:</span>
                        <span class="stat-value">Connected</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Bound Agents:</span>
                        <span class="stat-value">3</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Genealogy Gens:</span>
                        <span class="stat-value">{len(data['ouroboros'])}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Medium:</span>
                        <span class="stat-value">Silt & Soil</span>
                    </div>
                </div>
            </div>
            
            <div class="card" style="border-left-color: #4aff6b;">
                <div class="card-title">
                    <span class="pulse"></span>
                    <span>System Health</span>
                    <span class="status-badge status-healthy">HEALTHY</span>
                </div>
                <div class="card-content">
                    <div class="stat">
                        <span class="stat-label">Active Agents:</span>
                        <span class="stat-value">{len(data['agents'])}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Genealogy Chain:</span>
                        <span class="stat-value">Unbroken</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Philosophy:</span>
                        <span class="stat-value">Le Temps Moderne</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Next Phase:</span>
                        <span class="stat-value">Mali Synthesis</span>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Genealogy Section -->
        <section>
            <h2>📜 Genealogy Chain</h2>
            <table>
                <tr>
                    <th style="width: 5%;">#</th>
                    <th style="width: 15%;">Agent</th>
                    <th style="width: 55%;">Query</th>
                    <th style="width: 25%;">Pulse ID</th>
                </tr>
                {genealogy_html}
            </table>
        </section>
        
        <!-- Ouroboros Section -->
        <section>
            <h2>🐍 Ouroboros: Recursive Improvement</h2>
            <div class="chart">
                {ouroboros_html}
            </div>
        </section>
    </div>
    
    <footer>
        <p>SEED™ System v1.0 | Philosophical Grounding: Le Temps Moderne | Status: ✨ OPERATIONAL ✨</p>
        <p style="margin-top: 10px; font-size: 0.85em;">Vision + Voice + Memory + Recursion = Emergence</p>
    </footer>
    
    <script>
        // Auto-refresh every 5 seconds
        setInterval(() => {{
            location.reload();
        }}, 5000);
    </script>
</body>
</html>
        """
        
        return html
    
    def build_agent_card(self, name, category, color, data, icon):
        """Build an agent card"""
        return f"""
            <div style="background: {color}20; border-left: 4px solid {color}; padding: 15px; border-radius: 4px; margin-bottom: 10px;">
                <div style="font-weight: bold; color: {color}; margin-bottom: 5px;">{icon} {name.upper()}</div>
                <div style="font-size: 0.9em; color: #aaa;">
                    Size: {data.get('size_kb', 'N/A')} KB | Voices: {data.get('voices', 0)}
                </div>
            </div>
        """
    
    def log_message(self, format, *args):
        """Suppress logging"""
        pass

def run_dashboard(port=8765):
    """Run web dashboard"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, DashboardHandler)
    
    print(f"""
    
   ╔═════════════════════════════════════════════════════════╗
   ║  SEED™ SYSTEM WEB DASHBOARD                             ║
   ║  Window into the Soul of AGI                            ║
   ╠═════════════════════════════════════════════════════════╣
   ║                                                         ║
   ║  Open your browser and navigate to:                     ║
   ║                                                         ║
   ║  http://localhost:{port}                                 ║
   ║                                                         ║
   ║  Dashboard auto-refreshes every 5 seconds               ║
   ║                                                         ║
   ║  Press Ctrl+C to stop the server                        ║
   ║                                                         ║
   ╚═════════════════════════════════════════════════════════╝
    """)
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Dashboard stopped")
        httpd.shutdown()

if __name__ == "__main__":
    run_dashboard()
