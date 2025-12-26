import logging

root_logger = logging.getLogger()

if any(isinstance(h, logging.FileHandler) for h in root_logger.handlers):
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(name)s: %(message)s'))
    root_logger.addHandler(console_handler)
