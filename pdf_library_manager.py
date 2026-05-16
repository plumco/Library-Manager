#!/usr/bin/env python3
"""
PDF Library Manager
A comprehensive PDF management application with scanning, searching, and organization features.
"""

import os
import sqlite3
import hashlib
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from pathlib import Path
import subprocess
import platform
import threading


class PDFLibraryManager:
    """Main application class for PDF Library Manager"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Library Manager")
        self.root.geometry("1200x700")
        
        # Database setup
        self.db_path = "pdf_library.db"
        self.init_database()
        
        # Current scan status
        self.scanning = False
        self.scan_count = 0
        self.duplicate_count = 0
        
        # Setup UI
        self.setup_ui()
        
        # Load existing library
        self.refresh_library()
    
    def init_database(self):
        """Initialize SQLite database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pdfs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filepath TEXT UNIQUE NOT NULL,
                filename TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                date_added TEXT NOT NULL,
                category TEXT DEFAULT 'Uncategorized',
                file_hash TEXT NOT NULL,
                page_count INTEGER DEFAULT 0
            )
        ''')
        
        # Create index for faster searching
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_filename ON pdfs(filename)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_hash ON pdfs(file_hash)
        ''')
        
        conn.commit()
        conn.close()
    
    def setup_ui(self):
        """Setup the main user interface"""
        
        # Top Frame - Controls
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.pack(fill=tk.X)
        
        # Folder selection
        ttk.Label(top_frame, text="Scan Folder:").grid(row=0, column=0, padx=5)
        self.folder_var = tk.StringVar()
        self.folder_entry = ttk.Entry(top_frame, textvariable=self.folder_var, width=50)
        self.folder_entry.grid(row=0, column=1, padx=5)
        
        ttk.Button(top_frame, text="Browse", command=self.browse_folder).grid(row=0, column=2, padx=5)
        self.scan_btn = ttk.Button(top_frame, text="Scan Library", command=self.start_scan)
        self.scan_btn.grid(row=0, column=3, padx=5)
        
        # Search controls
        ttk.Label(top_frame, text="Search:").grid(row=1, column=0, padx=5, pady=5)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search)
        search_entry = ttk.Entry(top_frame, textvariable=self.search_var, width=50)
        search_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Action buttons
        ttk.Button(top_frame, text="Export List", command=self.export_list).grid(row=1, column=2, padx=5)
        ttk.Button(top_frame, text="Clear Database", command=self.clear_database).grid(row=1, column=3, padx=5)
        
        # Status bar
        status_frame = ttk.Frame(top_frame)
        status_frame.grid(row=2, column=0, columnspan=4, sticky='ew', pady=5)
        
        self.status_label = ttk.Label(status_frame, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(fill=tk.X, side=tk.LEFT, expand=True)
        
        self.count_label = ttk.Label(status_frame, text="PDFs: 0", relief=tk.SUNKEN)
        self.count_label.pack(side=tk.RIGHT, padx=5)
        
        # Middle Frame - Category filter
        filter_frame = ttk.Frame(self.root, padding="5")
        filter_frame.pack(fill=tk.X)
        
        ttk.Label(filter_frame, text="Category:").pack(side=tk.LEFT, padx=5)
        self.category_var = tk.StringVar(value="All")
        self.category_combo = ttk.Combobox(filter_frame, textvariable=self.category_var, 
                                          values=["All", "Uncategorized"], width=20, state='readonly')
        self.category_combo.pack(side=tk.LEFT, padx=5)
        self.category_combo.bind('<<ComboboxSelected>>', lambda e: self.on_search())
        
        ttk.Button(filter_frame, text="Set Category", command=self.set_category).pack(side=tk.LEFT, padx=5)
        
        # Main Frame - TreeView
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configure TreeView
        columns = ('filename', 'size', 'date_added', 'category', 'path')
        self.tree = ttk.Treeview(main_frame, columns=columns, show='tree headings', height=20)
        
        # Define headings
        self.tree.heading('#0', text='ID')
        self.tree.heading('filename', text='Filename')
        self.tree.heading('size', text='Size')
        self.tree.heading('date_added', text='Date Added')
        self.tree.heading('category', text='Category')
        self.tree.heading('path', text='Full Path')
        
        # Define column widths
        self.tree.column('#0', width=50, minwidth=50)
        self.tree.column('filename', width=300, minwidth=200)
        self.tree.column('size', width=100, minwidth=80)
        self.tree.column('date_added', width=150, minwidth=120)
        self.tree.column('category', width=150, minwidth=100)
        self.tree.column('path', width=400, minwidth=200)
        
        # Scrollbars
        vsb = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(main_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Bind double-click event
        self.tree.bind('<Double-1>', self.open_pdf)
        
        # Right-click context menu
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Open PDF", command=self.open_pdf)
        self.context_menu.add_command(label="Open Folder", command=self.open_folder)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Delete from Library", command=self.delete_entry)
        
        self.tree.bind('<Button-3>', self.show_context_menu)
    
    def browse_folder(self):
        """Open folder browser dialog"""
        folder = filedialog.askdirectory(title="Select folder containing PDFs")
        if folder:
            self.folder_var.set(folder)
    
    def start_scan(self):
        """Start scanning folder for PDFs in a separate thread"""
        if self.scanning:
            messagebox.showwarning("Scan in Progress", "A scan is already in progress!")
            return
        
        folder = self.folder_var.get()
        if not folder or not os.path.exists(folder):
            messagebox.showerror("Error", "Please select a valid folder!")
            return
        
        # Disable scan button
        self.scan_btn.config(state='disabled')
        self.scanning = True
        self.scan_count = 0
        self.duplicate_count = 0
        
        # Start scan in separate thread
        thread = threading.Thread(target=self.scan_folder, args=(folder,))
        thread.daemon = True
        thread.start()
    
    def scan_folder(self, folder_path):
        """Scan folder recursively for PDF files"""
        try:
            self.update_status("Scanning folder...")
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Walk through all subdirectories
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    if file.lower().endswith('.pdf'):
                        filepath = os.path.join(root, file)
                        
                        try:
                            # Get file stats
                            file_size = os.path.getsize(filepath)
                            date_added = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            
                            # Calculate file hash for duplicate detection
                            file_hash = self.calculate_hash(filepath)
                            
                            # Check if file already exists (by path or hash)
                            cursor.execute('SELECT id FROM pdfs WHERE filepath = ? OR file_hash = ?', 
                                         (filepath, file_hash))
                            existing = cursor.fetchone()
                            
                            if existing:
                                self.duplicate_count += 1
                                continue
                            
                            # Try to get page count (optional, may fail for some PDFs)
                            page_count = self.get_page_count(filepath)
                            
                            # Auto-categorize based on folder structure
                            category = self.auto_categorize(filepath, folder_path)
                            
                            # Insert into database
                            cursor.execute('''
                                INSERT INTO pdfs (filepath, filename, file_size, date_added, category, file_hash, page_count)
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            ''', (filepath, file, file_size, date_added, category, file_hash, page_count))
                            
                            self.scan_count += 1
                            
                            # Update status every 10 files
                            if self.scan_count % 10 == 0:
                                self.update_status(f"Scanned {self.scan_count} PDFs... (Duplicates: {self.duplicate_count})")
                            
                        except Exception as e:
                            print(f"Error processing {filepath}: {e}")
                            continue
            
            conn.commit()
            conn.close()
            
            # Update UI
            self.root.after(0, self.scan_complete)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Scan Error", f"Error during scan: {str(e)}"))
            self.scanning = False
            self.scan_btn.config(state='normal')
    
    def calculate_hash(self, filepath):
        """Calculate MD5 hash of file for duplicate detection"""
        hash_md5 = hashlib.md5()
        try:
            with open(filepath, "rb") as f:
                # Read file in chunks to handle large files
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except:
            return ""
    
    def get_page_count(self, filepath):
        """Try to get PDF page count (basic implementation)"""
        try:
            from pypdf import PdfReader
            reader = PdfReader(filepath)
            return len(reader.pages)
        except:
            return 0
    
    def auto_categorize(self, filepath, base_path):
        """Auto-categorize based on folder structure"""
        try:
            relative_path = os.path.relpath(filepath, base_path)
            parts = Path(relative_path).parts
            
            if len(parts) > 1:
                # Use first subdirectory as category
                return parts[0]
            else:
                return "Uncategorized"
        except:
            return "Uncategorized"
    
    def scan_complete(self):
        """Called when scan is complete"""
        self.scanning = False
        self.scan_btn.config(state='normal')
        
        message = f"Scan complete!\n\nNew PDFs added: {self.scan_count}\nDuplicates skipped: {self.duplicate_count}"
        messagebox.showinfo("Scan Complete", message)
        
        self.update_status(f"Scan complete - Added {self.scan_count} PDFs")
        self.refresh_library()
        self.update_category_list()
    
    def refresh_library(self):
        """Refresh the TreeView with all PDFs from database"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Load from database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, filename, file_size, date_added, category, filepath FROM pdfs ORDER BY date_added DESC')
        rows = cursor.fetchall()
        
        for row in rows:
            id_val, filename, size, date_added, category, filepath = row
            size_str = self.format_size(size)
            
            self.tree.insert('', 'end', text=str(id_val), 
                           values=(filename, size_str, date_added, category, filepath))
        
        conn.close()
        
        # Update count
        self.count_label.config(text=f"PDFs: {len(rows)}")
        self.update_status("Library loaded")
    
    def format_size(self, size_bytes):
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def on_search(self, *args):
        """Filter TreeView based on search query"""
        search_term = self.search_var.get().lower()
        category_filter = self.category_var.get()
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Load filtered data
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if category_filter == "All":
            if search_term:
                cursor.execute('''
                    SELECT id, filename, file_size, date_added, category, filepath 
                    FROM pdfs 
                    WHERE LOWER(filename) LIKE ? OR LOWER(filepath) LIKE ?
                    ORDER BY date_added DESC
                ''', (f'%{search_term}%', f'%{search_term}%'))
            else:
                cursor.execute('SELECT id, filename, file_size, date_added, category, filepath FROM pdfs ORDER BY date_added DESC')
        else:
            if search_term:
                cursor.execute('''
                    SELECT id, filename, file_size, date_added, category, filepath 
                    FROM pdfs 
                    WHERE category = ? AND (LOWER(filename) LIKE ? OR LOWER(filepath) LIKE ?)
                    ORDER BY date_added DESC
                ''', (category_filter, f'%{search_term}%', f'%{search_term}%'))
            else:
                cursor.execute('''
                    SELECT id, filename, file_size, date_added, category, filepath 
                    FROM pdfs 
                    WHERE category = ?
                    ORDER BY date_added DESC
                ''', (category_filter,))
        
        rows = cursor.fetchall()
        
        for row in rows:
            id_val, filename, size, date_added, category, filepath = row
            size_str = self.format_size(size)
            
            self.tree.insert('', 'end', text=str(id_val), 
                           values=(filename, size_str, date_added, category, filepath))
        
        conn.close()
        
        # Update count
        self.count_label.config(text=f"PDFs: {len(rows)}")
    
    def open_pdf(self, event=None):
        """Open selected PDF with default application"""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        filepath = item['values'][4]  # Full path is the 5th column
        
        if not os.path.exists(filepath):
            messagebox.showerror("Error", "File not found! It may have been moved or deleted.")
            return
        
        try:
            if platform.system() == 'Windows':
                os.startfile(filepath)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.run(['open', filepath])
            else:  # Linux
                subprocess.run(['xdg-open', filepath])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file: {str(e)}")
    
    def open_folder(self):
        """Open folder containing selected PDF"""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        filepath = item['values'][4]
        folder_path = os.path.dirname(filepath)
        
        if not os.path.exists(folder_path):
            messagebox.showerror("Error", "Folder not found!")
            return
        
        try:
            if platform.system() == 'Windows':
                os.startfile(folder_path)
            elif platform.system() == 'Darwin':
                subprocess.run(['open', folder_path])
            else:
                subprocess.run(['xdg-open', folder_path])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open folder: {str(e)}")
    
    def show_context_menu(self, event):
        """Show right-click context menu"""
        # Select item under cursor
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def delete_entry(self):
        """Delete selected entry from library (not the file)"""
        selection = self.tree.selection()
        if not selection:
            return
        
        if not messagebox.askyesno("Confirm Delete", 
                                   "Remove this PDF from the library?\n(The actual file will not be deleted)"):
            return
        
        item = self.tree.item(selection[0])
        pdf_id = item['text']
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM pdfs WHERE id = ?', (pdf_id,))
        conn.commit()
        conn.close()
        
        self.tree.delete(selection[0])
        self.update_status("Entry removed from library")
    
    def set_category(self):
        """Set category for selected PDFs"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select one or more PDFs to categorize")
            return
        
        # Create dialog for category input
        dialog = tk.Toplevel(self.root)
        dialog.title("Set Category")
        dialog.geometry("300x100")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Enter category name:").pack(pady=10)
        category_entry = ttk.Entry(dialog, width=30)
        category_entry.pack(pady=5)
        category_entry.focus()
        
        def save_category():
            category = category_entry.get().strip()
            if not category:
                messagebox.showwarning("Invalid Input", "Please enter a category name")
                return
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for item in selection:
                pdf_id = self.tree.item(item)['text']
                cursor.execute('UPDATE pdfs SET category = ? WHERE id = ?', (category, pdf_id))
            
            conn.commit()
            conn.close()
            
            dialog.destroy()
            self.refresh_library()
            self.update_category_list()
            self.update_status(f"Updated category for {len(selection)} PDF(s)")
        
        ttk.Button(dialog, text="Save", command=save_category).pack(pady=10)
    
    def update_category_list(self):
        """Update the category dropdown with available categories"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT DISTINCT category FROM pdfs ORDER BY category')
        categories = ['All'] + [row[0] for row in cursor.fetchall()]
        conn.close()
        
        self.category_combo['values'] = categories
    
    def export_list(self):
        """Export library list to text file"""
        filepath = filedialog.asksaveasfilename(
            title="Export Library List",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT filename, file_size, date_added, category, filepath FROM pdfs ORDER BY filename')
            rows = cursor.fetchall()
            conn.close()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("PDF LIBRARY EXPORT\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"Total PDFs: {len(rows)}\n")
                f.write(f"Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("=" * 80 + "\n\n")
                
                for filename, size, date_added, category, filepath in rows:
                    f.write(f"Filename: {filename}\n")
                    f.write(f"Size: {self.format_size(size)}\n")
                    f.write(f"Date Added: {date_added}\n")
                    f.write(f"Category: {category}\n")
                    f.write(f"Path: {filepath}\n")
                    f.write("-" * 80 + "\n")
            
            messagebox.showinfo("Export Complete", f"Library exported to:\n{filepath}")
            self.update_status("Library exported successfully")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"Error exporting library: {str(e)}")
    
    def clear_database(self):
        """Clear entire database (with confirmation)"""
        if not messagebox.askyesno("Confirm Clear", 
                                   "Are you sure you want to clear the entire library?\n\n" +
                                   "This will remove all entries from the database.\n" +
                                   "(PDF files themselves will not be deleted)"):
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM pdfs')
        conn.commit()
        conn.close()
        
        self.refresh_library()
        self.update_status("Database cleared")
        messagebox.showinfo("Database Cleared", "All library entries have been removed")
    
    def update_status(self, message):
        """Update status bar message"""
        self.root.after(0, lambda: self.status_label.config(text=message))


def main():
    """Main entry point"""
    root = tk.Tk()
    app = PDFLibraryManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()
