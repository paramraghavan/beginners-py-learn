from api import get_importer


if __name__ == "__main__":
    csv_sales = get_importer("csv").import_sales("product,amount\n Tea ,12.50\n")
    json_sales = get_importer("json").import_sales('[{"product":" Tea ","amount":"12.50"}]')
    assert csv_sales == json_sales
    print(csv_sales)
    try:
        get_importer("csv").import_sales("product,amount\nTea,-1\n")
    except ValueError as error:
        print(error)
