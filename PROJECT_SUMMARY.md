# Project Summary

This document provides a summary of the architecture of the Grocery Price Management System.

## Backend

The backend is a Python Flask application that provides a RESTful API for managing a grocery database. The application uses a SQLite database to store the grocery items.

### API Endpoints

*   `GET /GetItems`:
    *   Returns a list of all grocery items.
    *   Can be filtered by name using the `name` query parameter.
*   `GET /GetItemByNum`:
    *   Returns a single grocery item by its number.
    *   Requires the `num` query parameter.
*   `POST /AddNewItem`:
    *   Adds a new grocery item to the database.
    *   Expects a JSON payload with the item details.
*   `POST /UpdateItem`:
    *   Updates an existing grocery item.
    *   Expects a form data payload with the item details.

### Database Schema

The database consists of a single table called `ItemsTable` with the following columns:

*   `num`: INTEGER (Primary Key)
*   `name`: TEXT
*   `brand`: TEXT
*   `cost`: REAL
*   `quantity`: INTEGER
*   `shop`: TEXT
*   `location`: TEXT
*   `last_upd`: TEXT

## Frontend

The frontend is a simple HTML interface that uses Bootstrap and jQuery DataTables to display the grocery items. The interface allows users to:

*   View a list of all grocery items.
*   Search for specific items by name.
*   Click on an item to edit it.

There are also separate pages for adding a new item (`addNewItem.html`) and editing an item (`editItem.html`).

## Web Server

Nginx is used as a reverse proxy to the uWSGI server, which runs the Flask application. The Nginx configuration is in `docker_files/nginx.conf` and `docker_files/main-grocery.conf`. The uWSGI configuration is in `docker_files/uwsgi.ini`.

## Containerization

The entire application is containerized using Docker. The `Dockerfile` sets up the environment with Alpine Linux, Nginx, uWSGI, and Python. The `docker-compose.yml` file defines the `ngin-srv` service, which builds and runs the container.
