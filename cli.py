import argparse
import os
import sys
import pandas as pd
from typing import Any
from pymediainfo import MediaInfo
from PIL import Image
from fpdf import FPDF
import json
import matplotlib.pyplot as plt

def process_excel(filepath: str):
    print(f"\n[+] Processing Excel file: {filepath}")
    try:
        df = pd.read_excel(filepath)
        df = df.fillna("")
        columns = df.columns.tolist()
        
        print("\n--- Summary Statistics ---")
        for col in columns:
            numeric_col = pd.to_numeric(df[col], errors="coerce").dropna()
            if len(numeric_col) > 0:
                print(f"\nColumn: {col}")
                print(f"  Min:   {round(float(numeric_col.min()), 4)}")
                print(f"  Max:   {round(float(numeric_col.max()), 4)}")
                print(f"  Mean:  {round(float(numeric_col.mean()), 4)}")
                print(f"  Std:   {round(float(numeric_col.std()), 4)}")
                print(f"  Count: {int(len(numeric_col))}")
        
        # Optionally show first few rows
        print(f"\n[+] Successfully parsed {len(df)} rows. Here is a sample:")
        print(df.head(5).to_string(index=False))
        
        # Plotting prompt
        if len(columns) >= 2:
            export_graph = input("\nDo you want to generate a graph from this data? (y/n): ").strip().lower()
            if export_graph == 'y':
                print(f"Available columns: {', '.join(columns)}")
                x_col = input(f"Enter column for X-axis [default '{columns[0]}']: ").strip() or columns[0]
                y_col = input(f"Enter column for Y-axis [default '{columns[1]}']: ").strip() or columns[1]
                graph_type = input("Enter graph type (line, bar, area, pie) [default 'line']: ").strip().lower() or 'line'
                
                if x_col in columns and y_col in columns:
                    plt.figure(figsize=(10, 6))
                    df_plot = df.head(50)  # Limit to 50 rows for clarity if large
                    
                    try:
                        y_num = pd.to_numeric(df_plot[y_col], errors='coerce')
                        x_str = df_plot[x_col].astype(str)
                        
                        if graph_type == 'bar':
                            plt.bar(x_str, y_num, color='#ff0055')
                        elif graph_type == 'area':
                            plt.fill_between(x_str, y_num, color='#ff9900', alpha=0.4)
                            plt.plot(x_str, y_num, color='#ff9900')
                        elif graph_type == 'pie':
                            pie_data = y_num.dropna()
                            pie_labels = df_plot.loc[pie_data.index, x_col].astype(str)
                            plt.pie(pie_data, labels=pie_labels, autopct='%1.1f%%', startangle=140)
                        elif graph_type == 'line':
                            plt.plot(x_str, y_num, marker='o', color='#00f0ff')
                        else:
                            print(f"[-] Unknown graph type: {graph_type}. Falling back to 'line'.")
                            plt.plot(x_str, y_num, marker='o', color='#00f0ff')
                            graph_type = 'line'
                            
                        plt.title(f"{y_col} vs {x_col} ({graph_type.capitalize()} Chart)")
                        
                        if graph_type != 'pie':
                            plt.xlabel(x_col)
                            plt.ylabel(y_col)
                            plt.xticks(rotation=45)
                            plt.grid(True, linestyle='--', alpha=0.6)
                            
                        plt.tight_layout()
                        
                        out_name = f"{os.path.basename(filepath)}_{graph_type}_graph.png"
                        plt.savefig(out_name)
                        print(f"[+] Saved {graph_type} graph as {out_name}")
                        plt.close()
                    except Exception as pe:
                        print(f"[-] Could not generate plot: {pe}")
                else:
                    print("[-] Invalid columns provided.")
        
    except Exception as e:
        print(f"[-] Error processing Excel file: {e}")

def process_media(filepath: str):
    print(f"\n[+] Processing Media file: {filepath}")
    metadata = {}
    is_image = False
    
    try:
        try:
            with Image.open(filepath) as img:
                img.verify()
            with Image.open(filepath) as img:
                metadata["type"] = "Image"
                metadata["format"] = img.format
                metadata["resolution"] = f"{img.width}x{img.height}"
                metadata["mode"] = img.mode
                info_dict = {}
                for k, v in img.info.items():
                    if isinstance(v, (str, int, float, bool)):
                        info_dict[k] = v
                metadata["extra_info"] = info_dict
                is_image = True
        except Exception:
            media_info = MediaInfo.parse(filepath)
            metadata["type"] = "Video/Audio"
            tracks = []
            for track in media_info.tracks:
                track_data = track.to_data()
                tracks.append(track_data)
            metadata["tracks"] = tracks
            if len(tracks) == 0:
                 print("[-] Could not extract tracks from file.")
                 return
            
        print("\n--- Extracted Metadata ---")
        print(json.dumps(metadata, indent=2))
        
        # Export prompts
        export_json = input("\nDo you want to export this metadata to JSON? (y/n): ").strip().lower()
        if export_json == 'y':
            out_name = f"{os.path.basename(filepath)}_metadata.json"
            with open(out_name, "w") as f:
                json.dump(metadata, f, indent=2)
            print(f"[+] Exported JSON to {out_name}")
            
        export_pdf = input("Do you want to export this metadata to PDF? (y/n): ").strip().lower()
        if export_pdf == 'y':
            out_pdf = f"{os.path.basename(filepath)}_metadata.pdf"
            generate_pdf(metadata, filepath, out_pdf)
            print(f"[+] Exported PDF to {out_pdf}")
            

    except Exception as e:
        print(f"[-] Error processing Media file: {e}")


def generate_pdf(metadata: dict, filename: str, out_path: str):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 12, "Media Metadata Report", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, f"File: {filename}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    COL_LABEL_W = 65
    COL_VALUE_W = 125
    ROW_H = 8

    def write_row(label: str, value: str, highlight: bool = False):
        display_value = str(value)
        if len(display_value) > 300:
            display_value = display_value[:297] + "..."

        x_start = pdf.get_x()
        y_start = pdf.get_y()

        pdf.set_xy(x_start + COL_LABEL_W, y_start)
        pdf.set_text_color(30, 30, 30)
        pdf.set_font("Helvetica", "B", 10)
        if highlight:
            pdf.set_fill_color(220, 245, 255)
        else:
            pdf.set_fill_color(255, 255, 255)
            
        pdf.multi_cell(COL_VALUE_W, ROW_H, display_value, border=1, fill=True, align="L")
        y_after = pdf.get_y()
        actual_height = y_after - y_start

        pdf.set_xy(x_start, y_start)
        if highlight:
            pdf.set_fill_color(220, 245, 255)
        else:
            pdf.set_fill_color(240, 240, 240)
        pdf.set_text_color(80, 80, 80)
        pdf.set_font("Helvetica", "", 10)
        pdf.rect(x_start, y_start, COL_LABEL_W, actual_height, style="F")
        pdf.rect(x_start, y_start, COL_LABEL_W, actual_height, style="D")
        
        text_y = y_start + (actual_height - ROW_H) / 2
        pdf.set_xy(x_start + 1, text_y)
        pdf.cell(COL_LABEL_W - 2, ROW_H, str(label), align="L")

        pdf.set_xy(x_start, y_after)

    if metadata.get("type") == "Image":
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(0, 130, 180)
        pdf.cell(0, 10, "Image File", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        write_row("Format", metadata.get("format", "N/A"), True)
        write_row("Resolution", metadata.get("resolution", "N/A"))
        write_row("Color Mode", metadata.get("mode", "N/A"), True)
        for k, v in (metadata.get("extra_info") or {}).items():
            write_row(k.capitalize(), str(v))
    else:
        for i, track in enumerate(metadata.get("tracks", [])):
            pdf.set_font("Helvetica", "B", 13)
            pdf.set_text_color(0, 130, 180)
            pdf.cell(0, 10, f"Track {i+1}: {track.get('track_type', 'Unknown')}", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
            for key in ["format", "codec", "duration", "width", "height", "bit_rate", "frame_rate", "color_space", "file_size"]:
                if track.get(key):
                    write_row(key.replace("_", " ").capitalize(), str(track[key]), key in ["format", "codec"])
            pdf.ln(4)

    pdf.output(out_path)


def main():
    parser = argparse.ArgumentParser(description="Data & Media CLI Extractor Engine")
    parser.add_argument("--type", choices=["excel", "media"], help="Type of file to process")
    parser.add_argument("--file", help="Path to the file")
    
    args = parser.parse_args()

    file_type = args.type
    filepath = args.file

    # Interactive flow if no args provided
    if not file_type or not filepath:
        print("Welcome to Data & Media CLI")
        print("1. Process Excel/CSV data")
        print("2. Extract Media Metadata")
        try:
            choice = input("Enter choice (1 or 2): ").strip()
        except KeyboardInterrupt:
            print("\nExiting.")
            sys.exit(0)

        if choice == '1':
            file_type = "excel"
        elif choice == '2':
            file_type = "media"
        else:
            print("Invalid choice.")
            sys.exit(1)
            
        try:
            filepath = input(f"Enter the path to the {file_type} file: ").strip()
        except KeyboardInterrupt:
             print("\nExiting.")
             sys.exit(0)

    if filepath:
        filepath = filepath.strip('"').strip("'")

    if not os.path.exists(filepath):
        print(f"[-] File not found: {filepath}")
        sys.exit(1)

    if file_type == "excel":
        process_excel(filepath)
    elif file_type == "media":
        process_media(filepath)


if __name__ == "__main__":
    main()
