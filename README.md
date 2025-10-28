# Grocery Price Management System

This repository provides a web interface to manage grocery prices. It allows users to track the prices of grocery items from different shops and locations.

## Features

*   **View and search grocery items:** Users can view a list of all grocery items and search for specific items by name.
*   **Add new items:** Users can add new grocery items to the database, including information such as name, brand, cost, quantity, shop, and location.
*   **Edit existing items:** Users can edit the information of existing grocery items.
*   **Dockerized:** The entire application is containerized using Docker, making it easy to set up and run.

## Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

*   [Docker](https://docs.docker.com/get-docker/)
*   [Docker Compose](https://docs.docker.com/compose/install/)

### Installing

1.  Clone the repository:

    ```bash
    git clone https://github.com/your-username/your-repository.git
    ```

2.  Navigate to the project directory:

    ```bash
    cd your-repository
    ```

3.  Run the application using Docker Compose:

    ```bash
    docker-compose up
    ```

The application will be available at `http://localhost:9876`.

## Usage

1.  Open your web browser and navigate to `http://localhost:9876`.
2.  You will see a list of all the grocery items in the database.
3.  To search for an item, enter the name of the item in the search box and click the "Search" button.
4.  To add a new item, click the "Add New Item" button and fill out the form.
5.  To edit an item, click on the row of the item you want to edit.

## Contributing

Contributions are welcome! Please feel free to submit a pull request.
