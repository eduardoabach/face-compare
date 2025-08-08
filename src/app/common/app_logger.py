
import os
import logging
import logging.config
import logging.handlers
from structlog import configure, processors, stdlib, threadlocal, getLogger


class AppLogger(object):

    def __init__(self, log_name=__name__):
        
        self.processors = [
            stdlib.filter_by_level,
            self.add_app_log_info,
            stdlib.add_logger_name,
            stdlib.PositionalArgumentsFormatter(),
            processors.TimeStamper(fmt="iso"),
            processors.StackInfoRenderer(),
            processors.format_exc_info,
            processors.ExceptionPrettyPrinter(),
            processors.UnicodeDecoder(),
            stdlib.render_to_log_kwargs]
        configure(
            context_class=threadlocal.wrap_dict(dict),
            logger_factory=stdlib.LoggerFactory(),
            wrapper_class=stdlib.BoundLogger,
            processors=self.processors)

        self.transaction_id = None
        self.log_name = log_name
        self.log_config = {
            'version': 1,
            'disable_existing_loggers': False,
            'formatters': {
                'json': {
                    'format': '%(timestamp)s %(transaction_id)s %(environment)s'
                              '%(version)s %(levelname)s %(funcName)s '
                              '%(module)s %(lineno)d %(logger)s %(message)s',
                    'datefmt': '%Y-%m-%d %H:%M:%S',
                    '()': 'pythonjsonlogger.jsonlogger.JsonFormatter'
                }
            },
            'handlers': {
                'console': {
                    'class': 'logging.StreamHandler',
                    'level': os.getenv('LOG_LEVEL','DEBUG'),
                    'formatter': 'json',
                    'stream': 'ext://sys.stdout'
                }
            },
            'loggers': {
                '': {  # root logger
                    'handlers': [],
                    'level': os.getenv('LOG_LEVEL','DEBUG'),
                    'propagate': False
                },
                'werkzeug': {  # root logger
                    'handlers': [],
                    'level': os.getenv('LOG_LEVEL','DEBUG'),
                    'propagate': False
                },
                __name__: {
                    'handlers': ['console'],
                    'level': os.getenv('LOG_LEVEL','DEBUG'),
                    'propagate': False
                }
            }
        }
        logging.config.dictConfig(self.log_config)
        self.logger = getLogger(__name__)

    def add_app_log_info(self, _, __, event_dict):
        event_dict['app_name'] = self.log_name
        event_dict['environment'] = os.getenv('ENVIRONMENT','DSV')
        event_dict['version'] = os.getenv('APP_VERSION','NA')
        return event_dict

    def get_logger(self):
        return self.logger
