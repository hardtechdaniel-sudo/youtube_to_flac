import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from pytubefix import YouTube
from pytubefix.cli import on_progress
import ffmpeg

class YouTubeToFlacGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("YT to FLAC Easy")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        
        # Configurar estilo
        self.setup_styles()
        
        # Criar interface
        self.create_widgets()
        
        # Variáveis
        self.output_path = "downloads"
        self.ffmpeg_path = "C:/Users/danew/Downloads/ffmpeg-2025-08-07-git-fa458c7243-full_build/bin/ffmpeg.exe"
        
    def setup_styles(self):
        # Configurar cores do tema
        self.bg_start_color = "#8B5A5A"  # Reddish-brown start of gradient
        self.bg_end_color = "#4A2C2C"    # Darker grayish-brown end of gradient
        self.button_start_color = "#90EE90"  # Light teal
        self.button_end_color = "#20B2AA"    # Darker teal
        self.root.configure(bg=self.bg_start_color)
        
        # Configurar estilo do ttk
        style = ttk.Style()
        style.theme_use('clam')
        
        # Estilo do botão Start
        style.configure('Start.TButton',
                       background=self.button_start_color,
                       foreground='black',
                       font=('Arial', 12, 'bold'),
                       padding=6)
        style.map('Start.TButton',
                 background=[('active', self.button_end_color)])
        
        # Estilo da barra de progresso
        style.configure('Custom.Horizontal.TProgressbar',
                       troughcolor=self.bg_start_color,
                       background=self.button_start_color,
                       thickness=20)
    
    def create_widgets(self):
        # Criar Canvas para o fundo com gradiente
        self.canvas = tk.Canvas(self.root, width=500, height=400, highlightthickness=0, bg=self.bg_start_color)
        self.canvas.pack(fill='both', expand=True)
        
        # Simular gradiente no Canvas (de cima para baixo)
        for i in range(400):
            r = int(int(self.bg_start_color[1:3], 16) - (int(self.bg_start_color[1:3], 16) - int(self.bg_end_color[1:3], 16)) * i / 400)
            g = int(int(self.bg_start_color[3:5], 16) - (int(self.bg_start_color[3:5], 16) - int(self.bg_end_color[3:5], 16)) * i / 400)
            b = int(int(self.bg_start_color[5:7], 16) - (int(self.bg_start_color[5:7], 16) - int(self.bg_end_color[5:7], 16)) * i / 400)
            color = f'#{r:02x}{g:02x}{b:02x}'
            self.canvas.create_line(0, i, 500, i, fill=color)
        
        # Frame principal centrado
        main_frame = tk.Frame(self.canvas, bg=self.bg_start_color)
        self.canvas.create_window(250, 200, window=main_frame, anchor='center')
        
        # Título principal
        title_label = tk.Label(main_frame, text="yt to flac easy", 
                              font=('Arial', 24, 'bold'),
                              bg=self.bg_start_color, fg='white')
        title_label.pack(pady=(20, 5))
        
        # Subtítulo
        subtitle_label = tk.Label(main_frame, text="RekordBox VirtualDJ Serato", 
                                 font=('Arial', 10),
                                 bg=self.bg_start_color, fg='#E0E0E0')
        subtitle_label.pack(pady=(0, 30))
        
        # Frame para URL input
        url_frame = tk.Frame(main_frame, bg=self.bg_start_color)
        url_frame.pack(fill='x', pady=(0, 20))
        
        # Campo de entrada da URL
        self.url_var = tk.StringVar()
        self.url_entry = tk.Entry(url_frame, textvariable=self.url_var,
                                 font=('Arial', 12), width=40,
                                 bg='#FFFFFF', fg='black',
                                 relief='flat', bd=5)
        self.url_entry.pack(fill='x', ipady=8)
        self.url_entry.insert(0, "Cole a URL do YouTube aqui...")
        self.url_entry.bind('<FocusIn>', self.clear_placeholder)
        self.url_entry.bind('<FocusOut>', self.add_placeholder)
        
        # Botão START
        self.start_button = ttk.Button(main_frame, text="▶ START", 
                                     style='Start.TButton',
                                     command=self.start_conversion)
        self.start_button.pack(pady=20)
        
        # Barra de progresso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, style='Custom.Horizontal.TProgressbar',
                                           variable=self.progress_var,
                                           maximum=100, length=300)
        self.progress_bar.pack(pady=10)
        
        # Label de status
        self.status_var = tk.StringVar()
        self.status_var.set("Pronto para baixar")
        self.status_label = tk.Label(main_frame, textvariable=self.status_var,
                                    font=('Arial', 10),
                                    bg=self.bg_start_color, fg='white')
        self.status_label.pack(pady=5)
        
    def clear_placeholder(self, event):
        if self.url_entry.get() == "Cole a URL do YouTube aqui...":
            self.url_entry.delete(0, tk.END)
            self.url_entry.configure(fg='black')
    
    def add_placeholder(self, event):
        if self.url_entry.get() == "":
            self.url_entry.insert(0, "Cole a URL do YouTube aqui...")
            self.url_entry.configure(fg='gray')
    
    def select_output_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_path = folder
            messagebox.showinfo("Pasta selecionada", f"Arquivos serão salvos em:\n{folder}")
    
    def open_settings(self):
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Configurações")
        settings_window.geometry("400x200")
        settings_window.configure(bg=self.bg_start_color)
        
        tk.Label(settings_window, text="Caminho do FFmpeg:", 
                bg=self.bg_start_color, fg='white', font=('Arial', 10)).pack(pady=10)
        
        ffmpeg_frame = tk.Frame(settings_window, bg=self.bg_start_color)
        ffmpeg_frame.pack(fill='x', padx=20)
        
        self.ffmpeg_var = tk.StringVar()
        self.ffmpeg_var.set(self.ffmpeg_path)
        ffmpeg_entry = tk.Entry(ffmpeg_frame, textvariable=self.ffmpeg_var, width=40)
        ffmpeg_entry.pack(side='left', fill='x', expand=True)
        
        browse_btn = tk.Button(ffmpeg_frame, text="📁", 
                              command=self.browse_ffmpeg)
        browse_btn.pack(side='right', padx=(5,0))
        
        save_btn = tk.Button(settings_window, text="Salvar", 
                           command=lambda: self.save_settings(settings_window))
        save_btn.pack(pady=20)
    
    def browse_ffmpeg(self):
        file_path = filedialog.askopenfilename(
            title="Selecionar FFmpeg",
            filetypes=[("Executáveis", "*.exe"), ("Todos os arquivos", "*.*")]
        )
        if file_path:
            self.ffmpeg_var.set(file_path)
    
    def save_settings(self, window):
        self.ffmpeg_path = self.ffmpeg_var.get()
        messagebox.showinfo("Configurações", "Configurações salvas!")
        window.destroy()
    
    def progress_callback(self, stream, chunk, bytes_remaining):
        total_size = stream.filesize
        bytes_downloaded = total_size - bytes_remaining
        percentage = (bytes_downloaded / total_size) * 100
        self.progress_var.set(percentage)
        self.root.update_idletasks()
    
    def start_conversion(self):
        url = self.url_var.get()
        if not url or url == "Cole a URL do YouTube aqui...":
            messagebox.showerror("Erro", "Por favor, insira uma URL do YouTube")
            return
        
        thread = threading.Thread(target=self.convert_audio, args=(url,))
        thread.daemon = True
        thread.start()
    
    def convert_audio(self, url):
        try:
            self.start_button.configure(state='disabled')
            self.status_var.set("Baixando áudio...")
            self.progress_var.set(0)
            
            os.makedirs(self.output_path, exist_ok=True)
            
            yt = YouTube(url, on_progress_callback=self.progress_callback)
            audio_stream = yt.streams.filter(only_audio=True).first()
            
            if not audio_stream:
                raise Exception("Nenhum stream de áudio encontrado.")
            
            audio_file = audio_stream.download(output_path=self.output_path)
            
            self.status_var.set("Convertendo para FLAC...")
            self.progress_var.set(50)
            
            base, ext = os.path.splitext(audio_file)
            flac_file = base + ".flac"
            
            stream = ffmpeg.input(audio_file)
            stream = ffmpeg.output(stream, flac_file, format="flac", acodec="flac")
            ffmpeg.run(stream, cmd=self.ffmpeg_path, overwrite_output=True, quiet=True)
            
            os.remove(audio_file)
            
            self.progress_var.set(100)
            self.status_var.set("Conversão concluída!")
            
            messagebox.showinfo("Sucesso", f"Arquivo convertido salvo em:\n{flac_file}")
            
        except Exception as e:
            self.status_var.set("Erro na conversão")
            messagebox.showerror("Erro", f"Ocorreu um erro: {str(e)}")
        
        finally:
            self.start_button.configure(state='normal')
            self.progress_var.set(0)

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeToFlacGUI(root)
    root.mainloop()