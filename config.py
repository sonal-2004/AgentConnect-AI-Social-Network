import os
from pathlib import Path
ROOT = Path(__file__).parent
DB = os.getenv('DATABASE_PATH', str(ROOT / 'agents.db'))
