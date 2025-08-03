import math
import tkinter as tk
from tkinter import ttk, messagebox

class SpringCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Spring Calculator - ME 365 Lab 7")
        self.root.geometry("800x600")
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True)
        
        # Input Tab
        self.input_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.input_tab, text='Input Parameters')
        self.create_input_tab()
        
        # Results Tab
        self.results_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.results_tab, text='Results')
        self.create_results_tab()
        
        # Initialize variables
        self.results = {}
        self.setup_loading_toggle()
    
    def setup_loading_toggle(self):
        # Initialize loading toggle after UI is built
        self.toggle_dynamic_inputs()
        self.loading.trace('w', lambda *args: self.toggle_dynamic_inputs())
    
    def create_input_tab(self):
        # Main container frame
        input_frame = ttk.Frame(self.input_tab)
        input_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left side frame for selections
        left_frame = ttk.Frame(input_frame)
        left_frame.pack(side='left', fill='both', expand=True)
        
        # Right side frame for geometric parameters
        right_frame = ttk.Frame(input_frame)
        right_frame.pack(side='left', fill='both', expand=True)
        
        # --- Left Frame Components ---
        # End Type Selection
        end_frame = ttk.LabelFrame(left_frame, text="Spring End Type")
        end_frame.pack(fill='x', padx=5, pady=5)
        
        self.end_type = tk.IntVar(value=1)
        options = [
            ("1. Plain", 1),
            ("2. Plain and Ground", 2),
            ("3. Squared or Closed", 3),
            ("4. Squared and Ground", 4)
        ]
        for text, value in options:
            tk.Radiobutton(end_frame, text=text, variable=self.end_type, value=value).pack(anchor='w')
        
        # Material Selection
        material_frame = ttk.LabelFrame(left_frame, text="Spring Material")
        material_frame.pack(fill='x', padx=5, pady=5)
        
        self.material = tk.IntVar(value=1)
        materials = [
            ("1. Musicwire", 1),
            ("2. Hard-drawn Wire", 2),
            ("3. Chrome Vanadium Wire", 3),
            ("4. Chrome Silicon Wire", 4),
            ("5. 302 Stainless Wire", 5),
            ("6. Phosphor Bronze Wire", 6)
        ]
        for text, value in materials:
            tk.Radiobutton(material_frame, text=text, variable=self.material, value=value).pack(anchor='w')
        
        # Peening Selection
        peening_frame = ttk.LabelFrame(left_frame, text="Peening")
        peening_frame.pack(fill='x', padx=5, pady=5)
        
        self.peening = tk.IntVar(value=2)
        tk.Radiobutton(peening_frame, text="1. Peened", variable=self.peening, value=1).pack(anchor='w')
        tk.Radiobutton(peening_frame, text="2. Unpeened", variable=self.peening, value=2).pack(anchor='w')
        
        # Loading Selection
        loading_frame = ttk.LabelFrame(left_frame, text="Loading Type")
        loading_frame.pack(fill='x', padx=5, pady=5)
        
        self.loading = tk.IntVar(value=1)
        tk.Radiobutton(loading_frame, text="1. Static", variable=self.loading, value=1).pack(anchor='w')
        tk.Radiobutton(loading_frame, text="2. Cyclic", variable=self.loading, value=2).pack(anchor='w')
        
        # --- Dynamic Loading Inputs ---
        self.dynamic_frame = ttk.LabelFrame(left_frame, text="Cyclic Loading Parameters")
        
        # Max Force Input
        max_frame = ttk.Frame(self.dynamic_frame)
        max_frame.pack(fill='x', padx=5, pady=2)
        tk.Label(max_frame, text="Max Force (N):").pack(side='left')
        self.f_max = tk.DoubleVar()
        tk.Entry(max_frame, textvariable=self.f_max).pack(side='right', fill='x', expand=True)
        
        # Min Force Input
        min_frame = ttk.Frame(self.dynamic_frame)
        min_frame.pack(fill='x', padx=5, pady=2)
        tk.Label(min_frame, text="Min Force (N):").pack(side='left')
        self.f_min = tk.DoubleVar()
        tk.Entry(min_frame, textvariable=self.f_min).pack(side='right', fill='x', expand=True)
        
        # --- Right Frame Components ---
        # Geometric Parameters
        geo_frame = ttk.LabelFrame(right_frame, text="Geometric Parameters (mm)")
        geo_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.wire_d = tk.DoubleVar()
        self.outer_d = tk.DoubleVar()
        self.free_l = tk.DoubleVar()
        self.solid_l = tk.DoubleVar()
        
        # Create input fields with labels
        def create_input_field(frame, label, variable):
            container = ttk.Frame(frame)
            container.pack(fill='x', pady=2)
            tk.Label(container, text=label, width=20, anchor='w').pack(side='left')
            entry = tk.Entry(container, textvariable=variable)
            entry.pack(side='right', fill='x', expand=True)
            return entry
        
        create_input_field(geo_frame, "Wire Diameter (d):", self.wire_d)
        create_input_field(geo_frame, "Outer Diameter (Dₒ):", self.outer_d)
        create_input_field(geo_frame, "Free Length (L₀):", self.free_l)
        create_input_field(geo_frame, "Solid Length (Lₛ):", self.solid_l)
        
        # Warning label for geometry validation
        self.geo_warning = tk.Label(geo_frame, text="", fg="red")
        self.geo_warning.pack(pady=5)
        
        # --- Calculate Button (FIXED: Stays at bottom) ---
        button_frame = ttk.Frame(self.input_tab)
        button_frame.pack(fill='x', pady=10, side='bottom')
        
        tk.Button(button_frame, text="Calculate Spring Properties", 
                 command=self.calculate_spring, 
                 bg='#4CAF50', fg='white', padx=20, pady=5).pack()
    
    def toggle_dynamic_inputs(self):
        """Show/hide cyclic loading inputs based on selection"""
        if self.loading.get() == 2:
            self.dynamic_frame.pack(fill='x', padx=5, pady=5, before=self.input_tab.winfo_children()[-1])
        else:
            self.dynamic_frame.pack_forget()
    
    def validate_geometry(self):
        """Check for physically possible spring dimensions"""
        try:
            d = self.wire_d.get()
            D_o = self.outer_d.get()
            L_s = self.solid_l.get()
            L_0 = self.free_l.get()
            
            if not all([d > 0, D_o > 0, L_s > 0, L_0 > 0]):
                return False, "All dimensions must be positive"
            
            D = D_o - d  # Mean diameter
            if D <= 0:
                return False, "Outer diameter must be > wire diameter"
            
            if D < 3*d:
                return False, f"Mean diameter (D={D:.1f}mm) too small\nRecommended D ≥ 3×d ({3*d:.1f}mm)"
            
            if L_s >= L_0:
                return False, "Solid length must be < free length"
            
            if L_s < d:
                return False, f"Solid length too small\nMust be ≥ wire diameter ({d:.1f}mm)"
            
            C = D/d  # Spring index
            if C < 4 or C > 12:
                return False, f"Spring index C={C:.1f} outside\nrecommended range (4-12)"
            
            return True, "Geometry OK"
        
        except:
            return False, "Invalid input values"
    
    def calculate_spring(self):
        # Validate geometry first
        valid, message = self.validate_geometry()
        self.geo_warning.config(text=message)
        
        if not valid:
            self.geo_warning.config(fg="red")
            return
        
        self.geo_warning.config(fg="green")
        
        try:
            # Get all input values
            End = self.end_type.get()
            Material = self.material.get()
            Peening = self.peening.get()
            Loading = self.loading.get()
            
            Wire_d = self.wire_d.get()          # mm
            Outer_d = self.outer_d.get()        # mm
            Free_L = self.free_l.get()          # mm
            Solid_L = self.solid_l.get()        # mm
            
            Mean_d = Outer_d - Wire_d           # mm
            Wire_d_Imperial = Wire_d / 25.4     # inches
            
            # Material properties calculations
            if Material == 1:  # Musicwire
                S_ut = (2211 / (Wire_d ** 0.145)) * 1e6  # Pa
                S_sy = 0.65 * S_ut  # CORRECTED: Removed *0.1
                if Wire_d_Imperial < 0.032:
                    G = 82.7e9
                elif 0.033 <= Wire_d_Imperial <= 0.063:
                    G = 81.7e9
                elif 0.064 <= Wire_d_Imperial <= 0.125:
                    G = 81e9
                else:
                    G = 80e9
            
            elif Material == 2:  # Hard-drawn Wire
                S_ut = (1783 / (Wire_d ** 0.19)) * 1e6
                S_sy = 0.60 * S_ut
                if Wire_d_Imperial < 0.032:
                    G = 80.7e9
                elif 0.033 <= Wire_d_Imperial <= 0.063:
                    G = 80e9
                elif 0.064 <= Wire_d_Imperial <= 0.125:
                    G = 79.3e9
                else:
                    G = 78.6e9
            
            # Convert to meters for calculations
            Mean_d_m = Mean_d / 1000
            Wire_d_m = Wire_d / 1000
            Free_L_m = Free_L / 1000
            Solid_L_m = Solid_L / 1000
            
            # Spring geometry calculations
            if End == 1:  # Plain
                N_t = Solid_L / Wire_d - 1
                N_a = N_t
                Pitch = (Free_L - Wire_d) / N_a
            
            elif End == 2:  # Plain and Ground
                N_t = Solid_L / Wire_d
                N_a = N_t - 1
                Pitch = Free_L / (N_a + 1)
            
            # Spring calculations
            C = Mean_d_m / Wire_d_m  # Spring index
            K_b = (4*C + 2)/(4*C - 3)  # Wahl correction factor
            k = (G * Wire_d_m**4)/(8 * Mean_d_m**3 * N_a)  # Spring rate (N/m)
            F = k * (Free_L_m - Solid_L_m)  # Force (N)
            
            # Stress and safety factor calculations
            Tau = K_b * (8 * F * Mean_d_m)/(math.pi * Wire_d_m**3)
            n_s = S_sy / abs(Tau)  # Safety factor
            
            if Loading == 2:  # Cyclic loading
                F_max = self.f_max.get()
                F_min = self.f_min.get()
                F_a = (F_max - F_min) / 2  # Alternating force
                F_m = (F_max + F_min) / 2  # Mean force
                T_a = K_b * (8 * F_a * Mean_d_m)/(math.pi * Wire_d_m**3)
                T_m = K_b * (8 * F_m * Mean_d_m)/(math.pi * Wire_d_m**3)
                S_su = 0.67 * S_ut
                
                if Peening == 1:  # Peened
                    S_sa = 398e6
                    S_sm = 534e6
                else:  # Unpeened
                    S_sa = 241e6
                    S_sm = 379e6
                
                S_se = S_sa / (1 - (S_sm / S_su))
                n_f = (T_a / S_se + T_m / S_su) ** (-1)
                safety_result = f"Fatigue Safety Factor: {n_f:.2f}"
            else:
                safety_result = f"Static Safety Factor: {n_s:.2f}"
            
            # Store results
            self.results = {
                'Pitch': Pitch,
                'N_t': N_t,
                'N_a': N_a,
                'k': k,
                'F': F,
                'Safety_Result': safety_result,
                'Warning': "" if (1 <= n_s <= 10) or (Loading == 2 and 1 <= n_f <= 10) 
                          else "Warning: Safety factor outside typical range (1-10)"
            }
            
            # Display results
            self.display_results()
            self.notebook.select(self.results_tab)
            
        except Exception as e:
            messagebox.showerror("Calculation Error", f"An error occurred:\n{str(e)}")
    
    def create_results_tab(self):
        # Results display area
        results_frame = ttk.Frame(self.results_tab)
        results_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Text widget with scrollbar
        text_frame = ttk.Frame(results_frame)
        text_frame.pack(fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.results_text = tk.Text(text_frame, wrap=tk.WORD, 
                                  yscrollcommand=scrollbar.set,
                                  font=('Courier New', 10),
                                  padx=10, pady=10)
        self.results_text.pack(fill='both', expand=True)
        
        scrollbar.config(command=self.results_text.yview)
        
        # Initial placeholder text
        self.results_text.insert(tk.END, "Spring properties will appear here after calculation.\n")
        self.results_text.insert(tk.END, "Please go to the Input Parameters tab, enter your values,\n")
        self.results_text.insert(tk.END, "and click the 'Calculate Spring Properties' button.")
    
    def display_results(self):
        self.results_text.delete(1.0, tk.END)
        
        # Create formatted output
        output = [
            "SPRING CALCULATOR RESULTS",
            "="*50,
            f"{'Pitch:':<25}{self.results['Pitch']:.2f} mm",
            f"{'Total Coils (Nₜ):':<25}{self.results['N_t']:.1f}",
            f"{'Active Coils (Nₐ):':<25}{self.results['N_a']:.1f}",
            f"{'Spring Rate (k):':<25}{self.results['k']/1000:.2f} N/mm",
            f"{'Force (F):':<25}{self.results['F']:.2f} N",
            f"{self.results['Safety_Result']}",
            ""
        ]
        
        if self.results['Warning']:
            output.append(self.results['Warning'])
        
        # Insert formatted output
        for line in output:
            self.results_text.insert(tk.END, line + "\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = SpringCalculatorApp(root)
    root.mainloop()