FROM nginx:alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
# Copy only the static assets — never bake Dockerfile/.dockerignore/nginx.conf
# into the public web root.
COPY index.html style.css script.js /usr/share/nginx/html/

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
