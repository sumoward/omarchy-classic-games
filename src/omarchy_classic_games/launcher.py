"""Classic games launcher for Omarchy. Stdlib only.

Menu for Hangman, ASCII Roguelike, Away Team MUD, plus Solitaire
(Aisleriot) and Minesweeper (GNOME Mines) wrappers that detect the
Arch packages and print exact install commands when missing.
"""
import argparse, os, pathlib, shutil, subprocess, sys
GAMES=[
 ("hangman","Hangman","omarchy-hangman"),
 ("roguelike","ASCII Roguelike","omarchy-rogue"),
 ("mud","Away Team MUD","away-team-mud"),
 ("solitaire","Solitaire (Aisleriot)","aisleriot"),
 ("minesweeper","Minesweeper (GNOME Mines)","gnome-mines"),
]
INSTALL={"aisleriot":"sudo pacman -Syu aisleriot","gnome-mines":"sudo pacman -Syu gnome-mines"}
def find(cmd):
    p=shutil.which(cmd)
    if p: return p
    for base in [pathlib.Path(__file__).resolve().parents[3], pathlib.Path.home()/".local/bin"]:
        for cand in base.rglob(cmd):
            if cand.is_file(): return str(cand)
    return None
def status():
    rows=[]
    for key,name,cmd in GAMES:
        rows.append((key,name,cmd,find(cmd)))
    return rows
def launch(key):
    row=next((r for r in status() if r[0]==key),None)
    if not row: print(f"Unknown game: {key}"); return 2
    _,name,cmd,path=row
    if not path:
        print(f"{name} is not installed yet.")
        if cmd in INSTALL: print("Install it on Omarchy (capital S in -Syu):\n  "+INSTALL[cmd])
        else: print(f"Install the {cmd} repo from the suite, then re-run.")
        return 1
    print(f"Launching {name}...")
    return subprocess.call([path])
def menu():
    print("Omarchy Classic Games\n"+"="*22)
    for i,(key,name,cmd,path) in enumerate(status(),1):
        print(f"{i}. {name}  [{'ready' if path else 'not installed'}]")
    print("q. Quit")
    choice=input("> ").strip().lower()
    if choice in ("q","quit",""): return 0
    if choice.isdigit() and 1<=int(choice)<=len(GAMES): return launch(GAMES[int(choice)-1][0])
    return launch(choice)
def main(argv=None):
    ap=argparse.ArgumentParser(prog="omarchy-classic-games")
    ap.add_argument("game",nargs="?",choices=[g[0] for g in GAMES])
    ap.add_argument("--list",action="store_true",help="list games and install status")
    ap.add_argument("--demo",action="store_true",help="headless demo / self-test")
    a=ap.parse_args(argv)
    if a.demo:
        for key,name,cmd,path in status(): print(f"{key}: {name} -> {path or 'not installed'}")
        print("demo ok"); return 0
    if a.list:
        for key,name,cmd,path in status(): print(f"{key}\t{name}\t{'ready' if path else 'missing'}")
        return 0
    if a.game: return launch(a.game)
    return menu()
if __name__=="__main__": raise SystemExit(main())
