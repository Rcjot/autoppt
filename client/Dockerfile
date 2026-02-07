FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

RUN npm run build

EXPOSE 1313

# CMD ["npm", "run", "start"]
CMD ["npm", "run", "dev", "--", "-p", "1313"]

