# test_flow.py
import logging
import time

from prefect import flow, task
from prefect_dask import DaskTaskRunner

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@task
def simple_task(i: int):
    logger.info(f"Running simple task with input {i}.")
    time.sleep(1)
    return i + 1


@flow(name="Simple Test Flow", task_runner=DaskTaskRunner())
def simple_test_flow():
    logger.info("Starting the simple test flow.")
    inputs = [1, 2, 3, 4]
    results = simple_task.map(inputs)
    final = [res.result() for res in results]
    logger.info(f"Simple test flow finished with results: {final}")
    assert final == [2, 3, 4, 5]


if __name__ == "__main__":
    simple_test_flow()
