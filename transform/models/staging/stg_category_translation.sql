{{ config(materialized='view') }}

with source as (
    select * from {{ source('raw', 'raw_category_translation') }}
),

renamed as (
    select
        product_category_name as category_pt,
        product_category_name_english as category_en
    from source
)

select * from renamed