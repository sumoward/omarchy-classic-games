import sys, unittest
sys.path.insert(0,"src")
from omarchy_classic_games.launcher import GAMES, INSTALL, main, status
class T(unittest.TestCase):
    def test_five_games(self): self.assertEqual(len(GAMES),5)
    def test_wrappers(self): self.assertIn("aisleriot",INSTALL); self.assertIn("gnome-mines",INSTALL)
    def test_demo(self): self.assertEqual(main(["--demo"]),0)
    def test_status_rows(self): self.assertEqual(len(status()),5)
if __name__=="__main__": unittest.main()
