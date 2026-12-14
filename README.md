# PDF BatchKit · PDF merger and splitter

Combine PDFs in name order or split each file into page groups.

![PDF BatchKit worked example](example.png)

**[Download for Windows x64](https://github.com/OrbitLoom27/PDF-BatchKit/releases/latest/download/PDFBatchKit-v1.0.0-windows-x64.zip)** · [中文使用说明](#中文使用说明) · [Custom work on Ko-fi](https://ko-fi.com/quietloopscripts/commissions) · [All five tools](#more-tools)

## Quick start

1. Extract the ZIP and open `PDFBatchKit.exe`. This is an unsigned Windows build. You can also run the Python source below.
2. Select a folder containing your sample files. Only top-level files are processed. Dot-prefixed files, symbolic links and Office lock files are skipped.
3. Choose your options and select **Preview**. Check the proposed results.
4. Select **Create output** and confirm.

Each run writes to a separate folder inside the input folder. Originals are unchanged. If a run fails, check the reported output folder for partial results. Use trusted files and start with a small sample.

## How it works

Merge preserves page order within each file. Prefix filenames with 01, 02, etc. to set the order. In chunks mode each input starts a new sequence. Encrypted and empty PDFs are rejected. Use ordinary static PDFs. Signatures, forms, outlines and file-level metadata are not preserved reliably.

The app works locally. It has no upload step, account requirement or analytics.

## Python and command line

Use Python 3.12 with Tk for the desktop interface. On Linux you may need your distribution's `python3-tk` package. Run these commands from the repository folder in an activated virtual environment.

```sh
python -m pip install -r requirements.txt
python app.py
```

For the command line, replace `./sample` with your folder. The first command is a preview. The second performs the operation.

```sh
python app.py "./sample" --mode chunks --pages 3
python app.py "./sample" --mode chunks --pages 3 --apply
python app.py --help
python -m unittest -v
```

## Custom work

[Request a custom Python script](https://ko-fi.com/quietloopscripts/commissions?commissionAlias=99340f4564) · [Ask for a Python bug-fix quote](https://ko-fi.com/quietloopscripts/commissions?commissionAlias=ab3c295acc)

Send a short example of the input and expected output on Ko-fi before ordering. Use made-up data and remove any secrets. Please keep private files out of public GitHub issues.

## 中文使用说明

[下载 Windows 64 位版](https://github.com/OrbitLoom27/PDF-BatchKit/releases/latest/download/PDFBatchKit-v1.0.0-windows-x64.zip)，解压后双击 `PDFBatchKit.exe`。界面为英文。点击 Browse 选择文件夹，再点 Preview 预览，核对后点击 Create output 并确认。只处理当前目录，不递归。程序在本地运行，无需登录。

merge 按文件名依次合并，请用 01、02 等前缀控制顺序。chunks 将每个文件按指定页数拆分，尾段可不足一组。拒绝加密和空 PDF。适合静态文档，不保证保留签名、表单、书签和文档级元数据。

每次运行会在输入目录内创建独立输出目录，保留原文件。若运行中断，请检查输出目录中是否有未完成的文件。请使用可信输入，先用小样测试。

[需要其他功能？在 Ko-fi 联系我](https://ko-fi.com/quietloopscripts/commissions)

## More tools

[BatchRename](https://github.com/OrbitLoom27/BatchRename-Preview) · [SheetMerge](https://github.com/OrbitLoom27/SheetMerge-Excel-CSV) · [ImageShrink](https://github.com/OrbitLoom27/ImageShrink-Batch) · [FolderSort](https://github.com/OrbitLoom27/FolderSort-Preview)

## Release verification

Windows v1.0.0 ZIP SHA-256

`f70fa4ce56b98a2f1f7ad60dfdba76e54af41f49d1480975873f8c4843ae498c`
