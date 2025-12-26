#!/bin/bash
echo "Starting download of sample dataset..."
curl -L -o ~/Downloads/jira-dataset.zip\
  https://www.kaggle.com/api/v1/datasets/download/cesaranasco/jira-dataset
echo "Download completed. Unzipping..."
unzip ~/Downloads/jira-dataset.zip -d jira-dataset
echo "Unzipping completed. Removing zip file..."
rm ~/Downloads/jira-dataset.zip
