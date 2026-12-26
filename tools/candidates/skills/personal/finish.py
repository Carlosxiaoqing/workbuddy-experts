if __name__=="__main__":
    try:
        main()
    except ImportError as ex:
        sys.exit("缺少本地依赖，请核实 " + str(ex.name))
    except ValueError as ex:
        sys.exit(str(ex)[:320])
    except Exception:
        sys.exit("处理未完成，请检查文件格式、表头和输出路径，不要交付不完整文件。")
