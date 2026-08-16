import os
import urllib.request
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Constants
IBTRACS_NIO_URL = "https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.NI.list.v04r01.csv"
DEFAULT_TARGET_DIR = "data/external"

def create_directory_structure():
    """
    Creates the data directories if they do not exist.
    """
    dirs = [
        "data/raw",
        "data/processed",
        "data/external/rain_grid",
        "data/gazetteer"
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        logger.info(f"Directory verified: {d}")

def download_ibtracs_data(target_dir: str = DEFAULT_TARGET_DIR) -> str:
    """
    Downloads NOAA's IBTrACS Best Track database for the North Indian Ocean (NI).
    """
    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, "rsmc_best_tracks.csv")
    
    logger.info(f"Downloading IBTrACS North Indian Ocean (NIO) cyclone track database...")
    logger.info(f"Source URL: {IBTRACS_NIO_URL}")
    logger.info(f"Target Destination: {target_path}")
    
    try:
        urllib.request.urlretrieve(IBTRACS_NIO_URL, target_path)
        logger.info(f"Download completed successfully. Saved to: {target_path}")
        return target_path
    except Exception as e:
        logger.error(f"Failed to download cyclone tracks: {e}")
        logger.info("Please download the file manually and place it as 'data/external/rsmc_best_tracks.csv'")
        return ""

def download_imd_gridded_rainfall(start_year: int, end_year: int, target_dir: str = "data/external/rain_grid"):
    """
    Downloads IMD's 0.25 x 0.25 gridded rainfall data using `imdlib` helper instructions.
    """
    os.makedirs(target_dir, exist_ok=True)
    logger.info(f"Attempting to download IMD gridded daily rainfall data ({start_year} - {end_year}) using 'imdlib'...")
    
    try:
        import imdlib as imd
        logger.info("imdlib library detected. Commencing download...")
        # variable options: 'rain', 'tmin', 'tmax'
        imd.get_data("rain", start_year, end_year, fn_format="yearwise", file_dir=target_dir)
        logger.info(f"IMD gridded rainfall successfully downloaded to: {target_dir}")
    except ImportError:
        logger.warning("The 'imdlib' library is not installed in the current environment.")
        logger.info("To install imdlib and download gridded rain data, execute:")
        logger.info("  pip install imdlib")
        logger.info("And run the download script from python:")
        logger.info(f"  python -c \"import imdlib; imd.get_data('rain', {start_year}, {end_year}, file_dir='{target_dir}')\"")
    except Exception as e:
        logger.error(f"Failed to download IMD gridded rainfall data: {e}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Download external observational datasets for MEGH-VAANI validation.")
    parser.add_argument("--start-year", type=int, default=1998, help="Start year for IMD rainfall grids.")
    parser.add_argument("--end-year", type=int, default=2024, help="End year for IMD rainfall grids.")
    parser.add_argument("--skip-rain", action="store_true", help="Skip downloading gridded rain data.")
    parser.add_argument("--skip-cyclones", action="store_true", help="Skip downloading cyclone track data.")
    args = parser.parse_args()
    
    create_directory_structure()
    
    if not args.skip_cyclones:
        download_ibtracs_data()
        
    if not args.skip_rain:
        download_imd_gridded_rainfall(args.start_year, args.end_year)
        
    logger.info("Data download step execution completed.")
