# Spatial integration for county infrastructure inventories

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Linear roads and administrative county polygons occupy different spatial supports. County population is a separate statistical measure requiring compatible geography and dates.

## Geographic reasoning
Roads crossing a county border may be relevant to multiple counties, but their territorial length should be allocated to the portion in each county.

## Method selection
Create a reproducible county identifier system, prepare comparable clipped road length and join population using stable identifiers; report alternative rates if their meaning is clear.

## Python tools and resources
GeoPandas for clipping and spatial joins; PyProj for metric length; pandas for aggregation and key validation.

## Domain safeguards
Do not sum whole lengths for every intersecting county or infer transport connectivity from centerline length.

## Adaptive validation and interpretation
Check geographic coverage, duplicate lines, missing population, correct units and whether lengths reconcile when county geometries partition the same area.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
